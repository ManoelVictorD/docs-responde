# Runbook de operação: Docs Responde

Procedimento de operação derivado do README, dos workflows em
`.github/workflows/` e de `docs/ROLLBACK.md` e `docs/SLO.md` deste
repositório. Sem endpoint, contato ou etapa inventados: o que não
existe aqui não está neste roteiro.

## Escopo

Assistente que responde perguntas somente com base nos documentos internos indexados, citando documento, seção e linhas em cada afirmação, e recusa responder sem base documental. CLI em Python com resposta extrativa local por padrão, modelo de linguagem opcional validado, e demo estática que roda inteira no navegador, conforme o README.

## Subida local

- `uv sync --extra dev` (ou `pip install -e ".[dev]"`), com Python
  3.12 ou mais novo.
- Perguntar: `uv run docs-responde perguntar --docs examples/politicas
  "Quantos dias de férias eu tenho direito?"`, com `--json` para saída
  estruturada; `indexar` mostra o que seria indexado e `avaliar` roda
  o conjunto dourado com `--casos examples/avaliacao.json`.
- Códigos de saída: 0 respondida, 2 erro de entrada, 3 avaliação
  abaixo de 100%, 4 recusa por falta de base documental.
- Modelo opcional só por variável de ambiente
  (`DOCS_RESPONDE_PROVEDOR`, `DOCS_RESPONDE_MODELO`,
  `DOCS_RESPONDE_API_URL` e a chave em variável própria), nunca no
  repositório.

## Publicação

- Push na `main` dispara `.github/workflows/pages.yml`, que publica a
  pasta `docs` em https://manoelvictord.github.io/docs-responde/ , sem
  filtro de caminho, para deploy falho não ficar encalhado.
- Release sai por tag no padrão `v*.*.*`, pelo workflow `release.yml`.
  A CLI é instalada por quem a usa, sem instância pública.

## Saúde e verificação

- `uptime.yml` roda de hora em hora contra a demo publicada e o
  `.well-known/security.txt`; o orçamento de erro mensal é de 1% das
  verificações de uptime, conforme `docs/SLO.md`.
- Antes de publicar: `uv run pytest`, `uv run ruff check src tests`,
  `uv run bandit -r src` e a avaliação com conjunto dourado em 100%,
  pois acerto de fonte e recusa correta são a saúde deste produto.

## Incidente

- Resposta sem citação válida ou invenção sem base documental é o incidente grave: reproduza com documento de exemplo, sem documento interno real, corrija a trava com teste de regressão e só então republique; nunca afrouxe a trava anti-alucinação para responder mais.
- Registre o que foi observado, o commit em produção e o horário
  antes de corrigir; correção entra pelo fluxo normal, com CI verde,
  nunca por edição direta no artefato publicado.
- Vulnerabilidade ou segredo exposto nunca vai para issue pública:
  siga o canal privado de `SECURITY.md` e o roteiro de
  `INCIDENT-RESPONSE.md` quando ele existir na raiz.

## Rollback

- Identifique a última release ou tag boa em GitHub Releases.
- Restaure o artefato dela (no Pages, redeploy do commit da tag; em
  serviço ou binário, a imagem ou o instalador da release), sem tocar
  dado do usuário, conforme `docs/ROLLBACK.md`.
- Verifique depois da restauração: página ou serviço abrindo, console
  limpo e suíte verde no commit restaurado.
- Registre causa e correção no `CHANGELOG.md` antes de nova release.

## Contatos e papéis

- Mantenedor: conta `ManoelVictorD` no GitHub, dona deste repositório.
- Dúvida de uso e bug: templates de issue do repositório, sem dado
  pessoal nem segredo, conforme `SUPPORT.md`.
- Segurança: somente o relato privado descrito em `SECURITY.md`.
- Não há plantão, telefone nem e-mail de suporte publicados neste
  repositório; não prometa prazo de resposta que não esteja em
  `SUPPORT.md` ou `docs/SLO.md`.
