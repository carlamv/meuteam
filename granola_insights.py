#!/usr/bin/env python3
"""
granola_insights.py
-------------------
Lê as reuniões de hoje do Granola (cache local ou API) e gera
insights, temas para discussão e lista de tarefas usando Claude.

Uso:
    python3 granola_insights.py
    python3 granola_insights.py --date 2026-04-14
    python3 granola_insights.py --all      # todas as reuniões do cache

Requisitos:
    pip install anthropic requests

Credenciais:
    - Cache local (macOS): ~/Library/Application Support/Granola/cache-v3.json
    - API (opcional): defina GRANOLA_REFRESH_TOKEN e GRANOLA_CLIENT_ID
    - Claude: defina ANTHROPIC_API_KEY
"""

import json
import os
import sys
import argparse
import requests
from datetime import datetime, timezone, date
from pathlib import Path


# ---------------------------------------------------------------------------
# Constantes
# ---------------------------------------------------------------------------

GRANOLA_CACHE_PATHS = [
    Path.home() / "Library" / "Application Support" / "Granola" / "cache-v3.json",
    Path.home() / ".config" / "Granola" / "cache-v3.json",
    Path("/tmp/granola-cache-v3.json"),
]

GRANOLA_API_BASE = "https://api.granola.ai"
WORKOS_AUTH_URL = "https://api.workos.com/user_management/authenticate"

GRANOLA_HEADERS = {
    "Content-Type": "application/json",
    "User-Agent": "Granola/5.354.0",
}


# ---------------------------------------------------------------------------
# Leitura do cache local
# ---------------------------------------------------------------------------

def load_local_cache() -> dict | None:
    """Lê o cache local do Granola em macOS ou Linux."""
    for path in GRANOLA_CACHE_PATHS:
        if path.exists():
            print(f"[granola] Lendo cache local: {path}")
            with open(path, "r", encoding="utf-8") as f:
                raw = json.load(f)

            # Estrutura: {"cache": "<json-string>"}
            if "cache" in raw and isinstance(raw["cache"], str):
                return json.loads(raw["cache"])
            return raw

    return None


def extract_documents_from_cache(cache: dict) -> list[dict]:
    """Extrai a lista de documentos/reuniões do cache."""
    try:
        state = cache.get("state", cache)
        docs = state.get("documents", {})
        if isinstance(docs, dict):
            return list(docs.values())
        if isinstance(docs, list):
            return docs
    except Exception:
        pass
    return []


# ---------------------------------------------------------------------------
# API do Granola
# ---------------------------------------------------------------------------

def refresh_access_token(refresh_token: str, client_id: str) -> str:
    """Troca o refresh_token por um access_token via WorkOS."""
    resp = requests.post(WORKOS_AUTH_URL, json={
        "client_id": client_id,
        "grant_type": "refresh_token",
        "refresh_token": refresh_token,
    }, timeout=30)
    resp.raise_for_status()
    data = resp.json()

    # Persiste o novo refresh_token (single-use rotation)
    new_refresh = data.get("refresh_token")
    if new_refresh and new_refresh != refresh_token:
        env_hint = f"GRANOLA_REFRESH_TOKEN={new_refresh}"
        print(f"[granola] Novo refresh_token gerado — atualize sua variável de ambiente:\n  {env_hint}")

    return data["access_token"]


def get_token_from_supabase_json() -> tuple[str, str] | None:
    """Lê credenciais do arquivo supabase.json do Granola (macOS)."""
    supabase_path = Path.home() / "Library" / "Application Support" / "Granola" / "supabase.json"
    if not supabase_path.exists():
        return None

    with open(supabase_path, "r") as f:
        raw = json.load(f)

    # Pode ter workos_tokens como string JSON aninhada
    workos_raw = raw.get("workos_tokens", raw)
    if isinstance(workos_raw, str):
        workos_raw = json.loads(workos_raw)

    refresh_token = workos_raw.get("refresh_token")
    client_id = workos_raw.get("client_id") or os.environ.get("GRANOLA_CLIENT_ID")

    if refresh_token and client_id:
        return refresh_token, client_id
    return None


def fetch_documents_from_api(access_token: str, limit: int = 100) -> list[dict]:
    """Busca documentos via API oficial do Granola."""
    headers = {**GRANOLA_HEADERS, "Authorization": f"Bearer {access_token}"}
    resp = requests.post(
        f"{GRANOLA_API_BASE}/v2/get-documents",
        headers=headers,
        json={"limit": limit, "offset": 0, "include_last_viewed_panel": True},
        timeout=30,
    )
    resp.raise_for_status()
    data = resp.json()
    return data.get("documents", data) if isinstance(data, dict) else data


# ---------------------------------------------------------------------------
# Filtragem por data
# ---------------------------------------------------------------------------

def parse_doc_date(doc: dict) -> date | None:
    """Extrai a data de criação de um documento."""
    for field in ("created_at", "createdAt", "start_time", "startTime", "date"):
        val = doc.get(field)
        if val:
            try:
                dt = datetime.fromisoformat(str(val).replace("Z", "+00:00"))
                return dt.astimezone(timezone.utc).date()
            except Exception:
                pass
    return None


def filter_by_date(docs: list[dict], target: date) -> list[dict]:
    """Filtra documentos de uma data específica."""
    return [d for d in docs if parse_doc_date(d) == target]


# ---------------------------------------------------------------------------
# Formatação dos documentos para o prompt
# ---------------------------------------------------------------------------

def doc_to_text(doc: dict) -> str:
    """Converte um documento/reunião para texto legível."""
    lines = []

    title = doc.get("title") or doc.get("name") or "Sem título"
    lines.append(f"### {title}")

    created = doc.get("created_at") or doc.get("createdAt") or ""
    if created:
        lines.append(f"**Data/hora:** {created}")

    attendees = doc.get("attendees") or doc.get("participants") or []
    if attendees:
        names = []
        for a in attendees:
            if isinstance(a, dict):
                names.append(a.get("name") or a.get("email") or str(a))
            else:
                names.append(str(a))
        lines.append(f"**Participantes:** {', '.join(names)}")

    # Notas/conteúdo
    for field in ("notes", "content", "summary", "panels", "transcript"):
        val = doc.get(field)
        if val:
            if isinstance(val, (dict, list)):
                text = json.dumps(val, ensure_ascii=False)
            else:
                text = str(val)
            lines.append(f"\n**{field.capitalize()}:**\n{text[:3000]}")
            break

    return "\n".join(lines)


# ---------------------------------------------------------------------------
# Geração de insights com Claude
# ---------------------------------------------------------------------------

def generate_insights_with_claude(meetings_text: str, target_date: str) -> str:
    """Usa a API do Claude para gerar insights das reuniões."""
    api_key = os.environ.get("ANTHROPIC_API_KEY")
    bearer_token = os.environ.get("ANTHROPIC_BEARER_TOKEN")
    base_url = os.environ.get("ANTHROPIC_BASE_URL", "https://api.anthropic.com")

    if not api_key and not bearer_token:
        print("[erro] Defina ANTHROPIC_API_KEY ou ANTHROPIC_BEARER_TOKEN no ambiente")
        sys.exit(1)

    prompt = f"""Você é um assistente executivo especializado em análise de reuniões.
Analise as reuniões abaixo do dia {target_date} e produza em português:

## 📊 Insights Principais
- Identifique padrões, decisões importantes e pontos críticos
- Destaque o que foi resolvido e o que ficou em aberto
- Aponte riscos ou dependências relevantes

## 💬 Temas para Discussão
Liste os tópicos que merecem aprofundamento ou follow-up com o time

## ✅ Lista de Tarefas
Extraia ações concretas, responsáveis (quando mencionados) e prazos (quando citados)
Formato: - [ ] Tarefa | Responsável | Prazo

---
REUNIÕES DO DIA:

{meetings_text}
"""

    headers = {
        "Content-Type": "application/json",
        "anthropic-version": "2023-06-01",
    }
    if bearer_token:
        headers["Authorization"] = f"Bearer {bearer_token}"
    else:
        headers["x-api-key"] = api_key

    payload = {
        "model": "claude-opus-4-6",
        "max_tokens": 4096,
        "messages": [{"role": "user", "content": prompt}],
    }

    resp = requests.post(
        f"{base_url}/v1/messages",
        headers=headers,
        json=payload,
        timeout=120,
    )
    resp.raise_for_status()
    data = resp.json()
    return data["content"][0]["text"]


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------

def main():
    parser = argparse.ArgumentParser(description="Insights de reuniões do Granola")
    parser.add_argument("--date", default=date.today().isoformat(),
                        help="Data alvo (YYYY-MM-DD). Default: hoje")
    parser.add_argument("--all", action="store_true",
                        help="Processa todas as reuniões do cache (ignora filtro de data)")
    parser.add_argument("--output", default="granola_insights_output.md",
                        help="Arquivo de saída Markdown")
    args = parser.parse_args()

    target = date.fromisoformat(args.date)
    print(f"\n{'='*60}")
    print(f"  Granola Insights — {target.strftime('%d/%m/%Y')}")
    print(f"{'='*60}\n")

    documents = []

    # 1. Tenta cache local primeiro
    cache = load_local_cache()
    if cache:
        documents = extract_documents_from_cache(cache)
        print(f"[granola] {len(documents)} reunião(ões) no cache local")
    else:
        print("[granola] Cache local não encontrado, tentando API...")

        # 2. Tenta ler credenciais do supabase.json
        creds = get_token_from_supabase_json()
        refresh_token = os.environ.get("GRANOLA_REFRESH_TOKEN")
        client_id = os.environ.get("GRANOLA_CLIENT_ID")

        if creds:
            refresh_token, client_id = creds

        access_token = os.environ.get("GRANOLA_ACCESS_TOKEN")

        if not access_token and refresh_token and client_id:
            print("[granola] Renovando access_token via WorkOS...")
            access_token = refresh_access_token(refresh_token, client_id)

        if not access_token:
            print("\n[ATENÇÃO] Nenhuma credencial do Granola encontrada.\n")
            print("Opções para configurar:")
            print("  1. macOS: o cache é lido automaticamente de")
            print("     ~/Library/Application Support/Granola/cache-v3.json")
            print("  2. Variáveis de ambiente:")
            print("     export GRANOLA_ACCESS_TOKEN=seu_token")
            print("     export GRANOLA_REFRESH_TOKEN=seu_refresh_token")
            print("     export GRANOLA_CLIENT_ID=seu_client_id")
            print("\nCopie o cache do Granola para /tmp/granola-cache-v3.json")
            print("para rodar sem configuração adicional.\n")
            sys.exit(1)

        documents = fetch_documents_from_api(access_token)
        print(f"[granola] {len(documents)} reunião(ões) via API")

    # Filtra por data
    if not args.all:
        documents = filter_by_date(documents, target)
        print(f"[granola] {len(documents)} reunião(ões) em {target}")

    if not documents:
        print(f"\nNenhuma reunião encontrada para {target}.")
        print("Tente --all para ver todas as reuniões disponíveis.")
        sys.exit(0)

    # Formata para o prompt
    meetings_text = "\n\n---\n\n".join(doc_to_text(d) for d in documents)

    # Gera insights
    print(f"\n[claude] Analisando {len(documents)} reunião(ões)...")
    insights = generate_insights_with_claude(meetings_text, args.date)

    # Monta documento final
    header = f"""# Insights de Reuniões — {target.strftime('%d/%m/%Y')}

> Gerado automaticamente por granola_insights.py em {datetime.now().strftime('%d/%m/%Y %H:%M')}
> Reuniões analisadas: {len(documents)}

"""
    output = header + insights

    # Salva e exibe
    output_path = Path(args.output)
    output_path.write_text(output, encoding="utf-8")
    print(f"\n[ok] Insights salvos em: {output_path.absolute()}\n")
    print("=" * 60)
    print(output)
    print("=" * 60)


if __name__ == "__main__":
    main()
