# Insights de Reuniões — 14/04/2026

> Gerado automaticamente por granola_insights.py em 14/04/2026 23:31
> Reuniões analisadas: 3



# Análise de Reuniões — 14 de Abril de 2026

---

## 📊 Insights Principais

### Decisões Tomadas
- **Priorização mobile > web** para o próximo sprint — decisão estratégica que pode impactar entregas já planejadas para web.
- **Rafael assume liderança da squad de dados**, acumulando responsabilidades técnicas relevantes.
- **Spike de investigação de performance** agendado para sexta-feira (17/04) para tratar a degradação de 15% no banco de dados em produção.

### O que foi resolvido
- Definida a ordem de prioridade do roadmap Q2 (mobile primeiro, relatórios em maio).
- Encaminhamentos claros para o problema de churn (contato com clientes em risco + playbook de onboarding).

### O que ficou em aberto
- **Integração com Slack** continua bloqueada por dependência de infra — sem prazo ou plano de desbloqueio definido.
- **Contratação de engenheiro sênior** solicitada por Rafael, mas sem aprovação ou próximos passos concretos.
- **Dívida técnica no módulo de autenticação** reconhecida (3 sprints), mas sem decisão de quando será priorizada.
- **Proposta de desconto para renovação anual** — sem critérios ou alçada definidos.

### Riscos e Dependências Críticas

| Risco | Severidade | Contexto |
|---|---|---|
| **Performance do banco de dados -15%** | 🔴 Alta | Impacto em produção; investigação só na sexta-feira — risco de degradação contínua até lá |
| **Churn acima da meta (3.2% vs 2.5%)** | 🔴 Alta | 3 clientes em risco identificados; onboarding lento (21 dias) é fator contribuinte |
| **Integração Slack bloqueada** | 🟡 Média | Sem dono claro para desbloquear a dependência de infra |
| **Sobrecarga do Rafael** | 🟡 Média | Lidera squad de dados + proposta de micro-serviços + spike de performance + pedido de contratação sem resposta |
| **Meta de NPS (42→50 até junho)** | 🟡 Média | Gap de 8 pontos em ~2,5 meses sem plano de ação explícito |

---

## 💬 Temas para Discussão

1. **Bloqueio da integração com Slack** — É necessário escalar com o time de infra. Quem é o ponto focal? Qual o impacto no roadmap se atrasar mais?

2. **Estratégia de retenção e churn** — O onboarding de 21 dias parece ser um driver importante. Vale discutir: a meta de 2.5% é realista no curto prazo? Existe correlação entre tempo de onboarding e churn nos dados?

3. **Capacidade do time de engenharia** — Rafael está acumulando frentes críticas. A contratação do engenheiro sênior precisa de decisão rápida. Há budget aprovado?

4. **Dívida técnica vs. roadmap de produto** — 3 sprints para o módulo de autenticação é significativo. Quando isso entra no planejamento? Qual o risco de segurança se for adiado?

5. **Performance do banco de dados** — 15% de queda em produção merece atenção antes de sexta. Vale avaliar se é necessário um hotfix ou monitoramento mais agressivo já.

6. **Plano concreto para NPS 50** — Não houve discussão de ações específicas. O lançamento mobile e a melhoria de onboarding contribuem, mas é suficiente?

7. **Deals enterprise (R$ 240k ARR)** — Qual o estágio de cada deal? Existe alguma dependência de produto (ex: a feature de relatórios) para fechar essas negociações?

---

## ✅ Lista de Tarefas

### Produto & Engenharia
- [ ] Liderar a squad de dados no Q2 | **Rafael Mendes** | Imediato
- [ ] Realizar spike de investigação de performance do banco de dados | **Rafael Mendes** | 17/04/2026 (sexta-feira)
- [ ] Preparar proposta de arquitetura para micro-serviços | **Rafael Mendes** | 30/04/2026
- [ ] Desbloquear dependência de infra para integração com Slack | **A definir** | **Sem prazo definido** ⚠️
- [ ] Lançar feature de relatórios | **Equipe de Produto** | Maio/2026
- [ ] Avaliar e responder solicitação de contratação de engenheiro sênior | **Carla Vitorino** | **Sem prazo definido** ⚠️

### Vendas & Customer Success
- [ ] Criar playbook de onboarding acelerado | **Juliana Faria** | 20/04/2026
- [ ] Contatar os 3 clientes em risco de churn | **Pedro Alves** | Até 18/04/2026 (esta semana)
- [ ] Preparar proposta de desconto para renovação anual | **Marcos Lima** | **Sem prazo definido** ⚠️

### Revisões Agendadas
- [ ] Próxima revisão de roadmap Q2 | **Carla, Rafael, Ana** | 21/04/2026
- [ ] Próxima reunião de CS | **Carla, Juliana, Pedro, Marcos** | 21/04/2026

---

> **⚡ Ação recomendada:** Alinhar com Rafael a priorização das suas múltiplas frentes e garantir que o tema de performance do banco de dados não espere até sexta caso haja deterioração adicional. Definir dono para o desbloqueio da integração com Slack antes da revisão de 21/04.