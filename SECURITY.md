# Política de Segurança — Docs Responde

## Como relatar uma vulnerabilidade

Use o relato privado do GitHub (aba **Security → Report a vulnerability**)
ou envie e-mail para **victorduarterabelo@gmail.com** com o assunto
`[segurança] docs-responde`. Não abra issue pública com detalhes de
vulnerabilidade antes da correção.

- Primeira resposta: em até **5 dias úteis**.
- Vulnerabilidade crítica explorável: triagem em até **24 horas**.
- Correção publicada com crédito ao relator (se desejado) após a correção.

## Escopo

- Código Python em `src/docs_responde/` e a demo estática em `docs/`.
- Fora de escopo: provedores de modelo de terceiros configurados pelo
  operador (Ollama/endpoint compatível) e o conteúdo dos documentos que
  o operador indexar.

## Práticas do projeto

- Segredos fora do código: a chave do provedor vive só em variável de
  ambiente; Gitleaks (histórico completo) + TruffleHog com verificação
  rodam no CI; secret scanning e push protection ativos no GitHub.
- Dependências auditadas (pip-audit, Trivy, Socket Firewall, Dependabot)
  e Actions fixadas por SHA com lockfile verificado.
- Documento indexado é tratado como dado, nunca instrução; a saída de
  qualquer modelo é validada antes de virar resposta.
- `security.txt` publicado em
  https://manoelvictord.github.io/docs-responde/.well-known/security.txt
