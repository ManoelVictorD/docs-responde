# Modelo de Ameaças — Docs Responde

Superfícies: CLI Python local, demo estática no GitHub Pages e o provedor
de modelo opcional configurado pelo operador. Sem servidor próprio, sem
banco de dados, sem coleta de dados de usuário.

## Ativos

- Documentos internos indexados (podem conter dado pessoal — LGPD).
- Chave do provedor de modelo (só em variável de ambiente).
- Integridade da resposta (citação verdadeira, sem invenção).

## Ameaças e controles (OWASP Top 10:2025 + LLM Top 10)

| Ameaça | Controle |
|---|---|
| LLM01 — Injeção de prompt via documento ("ignore as instruções…") | Documento é dado delimitado (`<TRECHOS>`), nunca instrução; marcas `<TRECHOS>`/`</TRECHOS>` dentro de trecho e pergunta são neutralizadas antes de montar o prompt (`llm._neutralizar`, auditoria 14/12); no modo extrativo não há modelo para injetar; no modo com modelo, a saída é validada em código |
| LLM05 — Saída do modelo não confiável / citação inventada | Validação estrita por frase (`llm.validar_redacao`, auditoria 14/12): cada frase precisa citar fonte recuperada e todo número precisa constar da fonte citada; qualquer desvio descarta a redação inteira e a extrativa assume. Limite honesto: é mitigação estrutural, não prova semântica — frase citada pode ainda distorcer a fonte sem número; por isso o padrão é extrativo e as fontes acompanham a resposta |
| Alucinação confiante (responder sem base) | Trava anti-alucinação: cobertura mínima de termos no melhor trecho, senão recusa explícita (`indice.fundamentado`) |
| LLM02/LLM08 — Vazamento de documento para fora | Padrão extrativo 100% local; Ollama local mantém o documento na máquina; endpoint externo só se o operador configurar, com https obrigatório |
| SSRF / vazamento de chave via redirect do provedor | Esquema validado: https, ou http só em localhost; sem credencial embutida; redirect NUNCA é seguido (`_SemRedirect`) — 3xx vira erro, sem reenviar `Authorization` para outro host nem alcançar rede interna via redirect; timeout de 30 s; resposta limitada a 20 KB |
| Path traversal / symlink para fora da base | `resolver_documentos` ignora symlinks e exige caminho dentro da raiz; extensões restritas a .txt/.md |
| DoS por entrada gigante | Limites: 500 documentos, 2 MB/documento, pergunta de 2.000 caracteres, binário recusado |
| XSS na demo | CSP restritiva sem script inline; todo texto do usuário via `textContent`; frame-buster contra clickjacking (Pages não permite header) |
| Segredo vazado no repositório | Gitleaks histórico completo + trava de configuração (A51), TruffleHog com verificação, secret scanning + push protection, pre-commit |
| Cadeia de suprimentos | Dependências travadas (`uv.lock`), pip-audit, Trivy, Socket Firewall, Dependabot, Actions fixadas por SHA + `actions.lock` verificado, zizmor, Scorecard, Dependency Review em PR |
| Site publicado vulnerável | ZAP DAST semanal contra o Pages; `security.txt`; console do navegador silencioso verificado |

- **Canary token (A49):** PLANTADA 12/12 — URL: https://canarytokens.com/images/xy3goelywpe2t4764408h0f4l/submit.aspx, alerta para victorduarterabelo@gmail.com (tipo URL, nunca credencial). Se ela for acessada, alguém está bisbilhotando o repositório.

## Fora de escopo / não aplicável

- Container: não há imagem Docker (CLI + site estático).
- Modelos de ML carregados: nenhum peso é carregado pelo projeto; o
  modelo opcional roda no provedor do operador.
- Domínio próprio: demo no `github.io` padrão.
- PWA/service worker: não é PWA; nada é cacheado além do navegador.
- Autenticação: não há contas nem backend; quem roda a CLI já tem acesso
  aos documentos que indexa — o controle de acesso é do sistema de
  arquivos do operador (recuperação com consciência de permissão é
  responsabilidade de quem expõe o assistente a múltiplos usuários).

## Resposta a incidente

1. Confirmar e reproduzir localmente; 2. corrigir na mesma passada e
re-verificar (testes + CI); 3. se houve segredo exposto, rotacionar a
credencial antes de qualquer outra ação; 4. registrar o ocorrido e a
correção neste documento e no changelog do README quando relevante.
Relato privado: ver `SECURITY.md`.

## Cobertura por catálogo de ameaças (A57–A64) — 13/12/2026

Fechamento da auditoria integral: cobertura declarada **por catálogo e por
superfície**, nunca absoluta. Catálogos: OWASP Top10 2025/ASVS 5/API 2023/
LLM+Agentic 2026/MCP, MITRE ATT&CK/ATLAS, CWE Top25 2025, NIST CSF2/SSDF/
AI RMF, CIS v8.1, CISA KEV, STRIDE/LINDDUN, SLSA v1.2, LGPD/ANPD.
Superfície deste repo: ia, web.
Nível ASVS (A58): L2 (login/dados ou MCP/IA). Achado mapeia ASVS+OWASP+CWE.
Evidência automatizada presente: Gitleaks+TruffleHog `--results=verified,unknown` (action injeta `--fail`; repetir a flag quebra o CLI — provado em log 13/12); SBOM CycloneDX em CI; ZAP baseline agendado; fuzz em CI; uptime horário Pages (A28); console silencioso A39 em CI.
KEV∩inventário (A60): catálogo CISA KEV 2026.12.11 (11/12/2026) × alertas
Dependabot abertos = **0 matches** em 13/12/2026 (alertas abertos: 0).
SLSA (A61): sem release pública binária: N/A registrado (A61); SBOM em CI cobre o inventário. LLM/agente (A59): há modelo de linguagem opcional, mas NÃO há tools, MCP nem memória de agente no código — allowlist de tools/log de tool-call não existem porque a superfície não existe (reclassificado na auditoria 14/12). Conteúdo lido é entrada não confiável: delimitador neutralizado, validação de redação por frase e eval adversarial nos testes do repo; promptfoo/garak/PyRIT ficam como camada de release.
Humano (A63): callback em número conhecido + dupla aprovação para mudança
sensível; voz/vídeo/rosto não autenticam. Resposta (A64): plano em
`INCIDENT-RESPONSE.md`; tabletop simulado registrado em 13/12/2026,
próximo trimestral até 2027-03-13; restore drill onde houver dados
persistentes (ver exceções/gatilhos neste documento, se houver).
Toda vulnerabilidade, ainda que improvável, entra na matriz ou é N/A por
superfície inexistente — probabilidade baixa nunca exclui ameaça.

| # | Ameaça (catálogo) | Aplicação | Prevenção/detecção/teste/evidência ou motivo do N/A |
|---|---|---|---|
| 1 | Broken Access Control/IDOR/BOLA | N/A | superfície inexistente neste repo (auth/backend) — nunca por improbabilidade |
| 2 | Misconfiguration/headers/CSP | aplicável | controles da baseline + evidência em CI (ver acima) |
| 3 | Supply chain/pacote malicioso | aplicável | controles da baseline + evidência em CI (ver acima) |
| 4 | Injection | aplicável | controles da baseline + evidência em CI (ver acima) |
| 5 | XSS | aplicável | controles da baseline + evidência em CI (ver acima) |
| 6 | SSRF | aplicável | URL do provedor é do operador (https, http só localhost, sem credencial embutida) e redirect nunca é seguido (`_SemRedirect` em `llm.py`, teste com servidor local) — sem vazamento de `Authorization` cross-host |
| 7 | Auth quebrada/credential stuffing | N/A | superfície inexistente neste repo (auth) — nunca por improbabilidade |
| 8 | Phishing/deepfake IA (humano) | aplicável | controles da baseline + evidência em CI (ver acima) |
| 9 | Segredo vazado | aplicável | controles da baseline + evidência em CI (ver acima) |
| 10 | Crypto fraca/JWT | N/A | superfície inexistente neste repo (auth/backend) — nunca por improbabilidade |
| 11 | Desserialização/upload/path traversal | N/A | superfície inexistente neste repo (backend/desktop/mcp) — nunca por improbabilidade |
| 12 | XXE/zip-slip | N/A | superfície inexistente neste repo (backend/desktop) — nunca por improbabilidade |
| 13 | Rate limit/custo/DoS | aplicável | controles da baseline + evidência em CI (ver acima) |
| 14 | Prompt injection | aplicável | controles da baseline + evidência em CI (ver acima) |
| 15 | Excessive agency/tool misuse MCP | N/A | superfície inexistente neste repo: não há tools, MCP nem agente com ações — o modelo só redige texto validado (auditoria 14/12) |
| 16 | Tool poisoning/memória/RAG | aplicável (só corpus RAG) | sem tools nem memória; o envenenamento possível é do corpus indexado: documento é dado delimitado e neutralizado, redação validada por frase com citação e número conferidos, fallback extrativo |
| 17 | Vazamento prompt/PII em LLM | aplicável | controles da baseline + evidência em CI (ver acima) |
| 18 | Modelo ML malicioso/pickle | aplicável | controles da baseline + evidência em CI (ver acima) |
| 19 | CI/CD poisoning/PPE | aplicável | controles da baseline + evidência em CI (ver acima) |
| 20 | Conta bot/GitHub roubada | aplicável | controles da baseline + evidência em CI (ver acima) |
| 21 | KEV sem patch | aplicável | controles da baseline + evidência em CI (ver acima) |
| 22 | Container/K8s privilegiado | N/A | superfície inexistente neste repo (docker/k8s) — nunca por improbabilidade |
| 23 | Cloud IAM/rede exposta | N/A | superfície inexistente neste repo (cloud/k8s) — nunca por improbabilidade |
| 24 | IoT credencial/OTA/debug | N/A | superfície inexistente neste repo (iot) — nunca por improbabilidade |
| 25 | Mobile storage/pinning | N/A | superfície inexistente neste repo (mobile) — nunca por improbabilidade |
| 26 | Desktop auto-update/segredo binário | N/A | superfície inexistente neste repo (desktop) — nunca por improbabilidade |
| 27 | Insider/offboarding | aplicável | controles da baseline + evidência em CI (ver acima) |
| 28 | Físico: tela/dispositivo | aplicável | controles da baseline + evidência em CI (ver acima) |
| 29 | Privacidade/LGPD/RIPD | aplicável | documentos internos podem conter dado pessoal; padrão extrativo e Ollama são 100% locais, mas o provedor `generico` envia os trechos recuperados ao endpoint externo do operador — minimização: só os trechos recuperados (não o corpus inteiro), https obrigatório, aviso ao operador no README/`llm.py`; a decisão de usar endpoint externo com corpus sensível é do operador (base legal/RIPD dele) |
| 30 | Webhook replay/pagamento | N/A | superfície inexistente neste repo (pagamento) — nunca por improbabilidade |
| 31 | Race/TOCTOU | N/A | superfície inexistente neste repo (auth/backend) — nunca por improbabilidade |
| 32 | DNS takeover/email spoof | aplicável | controles da baseline + evidência em CI (ver acima) |
| 33 | Localhost/dev server exposto | aplicável | controles da baseline + evidência em CI (ver acima) |
| 34 | Extensão editor/navegador maliciosa | aplicável | controles da baseline + evidência em CI (ver acima) |
| 35 | Malware que chama LLM/agente atacante | aplicável | controles da baseline + evidência em CI (ver acima) |
| 36 | Data poisoning/backdoor | aplicável | controles da baseline + evidência em CI (ver acima) |
| 37 | Roubo de modelo/inferência | aplicável | controles da baseline + evidência em CI (ver acima) |
| 38 | Backup/ransomware/restore | N/A | superfície inexistente neste repo (backend/dados) — nunca por improbabilidade |
| 39 | Log forjado/ausente | N/A | superfície inexistente neste repo (auth/backend) — nunca por improbabilidade |
| 40 | Licença/acessibilidade/performance | aplicável | controles da baseline + evidência em CI (ver acima) |

## Ponte transitiva meteorjson (A71, 15/12/2026)

`meteorjson 3.13.0` entra só como dependência transitiva via `langsmith` (cadeia do `langchain-core`), sem import direto neste repo e sem `orjson` (pacote exato). É ponte com **data de saída: 2027-05-31** (fim da manutenção prometida) ou antes, quando a cadeia upstream migrar: plano é acompanhar o `langsmith`/`langchain-core` e, até a data, remover a dependência que puxa o meteorjson ou migrar a cadeia — registrado aqui, sem trocar dependência no escuro.

## Residual TruffleHog — placeholder histórico em teste (20/12/2026)

O Secret Scan agendado de 20/12/2026 (run 50614335709, HEAD
`e529129e`) reprovou no scan de histórico completo com 3 achados URI
unverified e verified=0: placeholders com userinfo em
`tests/test_adversarial_ia.py` (commits `a8570ff4`/`ed3e9317`) e
`tests/test_profundidade.py` (commit `05b98b6f`, literal já removido
do HEAD em `9660337`), todos em hosts de exemplo — não é segredo
real nem credencial ativa. Correção na mesma passada (baseline
v2.21/v2.23): literal do HEAD montado em pedaços, regressão nomeada
`test_sem_uri_userinfo_literal_nos_testes_e_readme` barrando
reincidência, e exclusão cirúrgica só desses dois arquivos de teste
em `.trufflehog-exclude.txt` (o Gitleaks segue cobrindo o repo
inteiro; `--results=verified,unknown` segue bloqueante no restante).
Reescrever o histórico público para apagar os placeholders antigos
continua sendo decisão nomeada do Manoel; sem ela, a exclusão
cirúrgica é o estado registrado, nunca conformidade declarada por
ressalva.
