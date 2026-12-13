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
| LLM01 — Injeção de prompt via documento ("ignore as instruções…") | Documento é dado delimitado (`<TRECHOS>`), nunca instrução; no modo extrativo não há modelo para injetar; no modo com modelo, a saída é validada em código |
| LLM05 — Saída do modelo não confiável / citação inventada | Validação estrita: redação sem citação ou com citação fora das fontes recuperadas é descartada e a extrativa assume (`llm.validar_redacao`) |
| Alucinação confiante (responder sem base) | Trava anti-alucinação: cobertura mínima de termos no melhor trecho, senão recusa explícita (`indice.fundamentado`) |
| LLM02/LLM08 — Vazamento de documento para fora | Padrão extrativo 100% local; Ollama local mantém o documento na máquina; endpoint externo só se o operador configurar, com https obrigatório |
| SSRF via URL do provedor | Esquema validado: https, ou http só em localhost; sem credencial embutida na URL; timeout de 30 s; resposta limitada a 20 KB |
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
