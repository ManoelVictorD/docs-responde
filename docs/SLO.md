# SLO e recuperação — Docs Responde

- **Objetivo:** demonstração/serviço disponível e íntegro; orçamento
  de erro mensal de 1% das verificações de uptime (quando há uptime).
- **Detecção:** workflow de uptime/console do CI; falha abre alerta e
  só fecha com recuperação verificada, nunca por silêncio.
- **Recuperação:** rollback pela release anterior (docs/ROLLBACK.md);
  dado local do usuário não é tocado pela recuperação.
- **Revisão:** SLO e orçamento revistos a cada rotação de especialistas.
## Orçamento de erro do assistente (ESP-10, 2026-12-26)

O serviço é responder só com base nos documentos: resposta inventada,
citação errada ou recusa quando havia base são falhas do mesmo tamanho
que indisponibilidade. SLO: 99,5% em janela móvel de 30 dias sobre a
suíte de fundamentação verde e a demonstração no ar, orçamento de
0,5%. O mantenedor apura a cada release e registra o consumo aqui com
a versão do índice avaliada.

Estourado o orçamento, param as mudanças de recuperação e de redação:
nenhum ajuste de limiar de cobertura, nenhum provedor novo de modelo e
nenhuma troca de formato de citação até a janela se recuperar. Só
passam correção urgente nomeada (resposta sem fonte, citação trocada,
documento vazando entre índices) e correção de segurança. Quem decide
a retomada é o mantenedor, com a apuração escrita neste arquivo.
