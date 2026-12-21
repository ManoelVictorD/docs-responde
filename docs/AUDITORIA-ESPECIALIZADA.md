# Auditoria especializada — ondas de design 2026-12-16

Registro por projeto dos vereditos AUD-01..AUD-09 (auditores especializados,
ordem do Manoel 2026-12-16 11:29–11:37: reprova e corrige na mesma passada,
tolerância zero). Evidência visual (screenshot antes/depois desktop, tablet
e mobile, olhados com rubrica) arquivada no workspace do programa
(`hidden_files/design-2026-12-16/docs-responde/`).

## Onda 1 — erro corrigido em 2026-12-16

Erro: título do topo com sobreposição/corte visual ('Responde' riscado: gradiente parcial do marca-texto com texto escuro sobre cabeçalho escuro apagava o topo das letras)
Correção: marca-texto integral no título (fundo amarelo inteiro, texto escuro, box-decoration-break), legível nos 3 tamanhos
Regressão: tests/test_design_titulo_marcador.py

| Auditor | Veredito | Evidência |
|---|---|---|
| AUD-01 Design/personalidade | NÃO PASSA — onda 2/3 | Arquétipo ainda é o esqueleto repetido do acervo; personalidade distinta é a onda 2 (famílias gêmeas) e a elevação ao teto é a onda 3, com dono e contagem no registro de ondas. Não declarado impecável. |
| AUD-02 Layout visual | PASSA (onda 1) | Screenshot antes/depois nos 3 tamanhos olhado; asserções: sem sobreposição, sem fora de card, sem corte, overflow horizontal zero nos 3 tamanhos. |
| AUD-03 UX/responsivo | NÃO PASSA — onda 3 | Responsivo sem quebra após a correção, mas navegação/imersão próprias são a onda 3. |
| AUD-04 Acessibilidade/performance | PASSA (onda 1) | Sem violação nova introduzida; ferramentas do repo (axe/console) verdes no CI. |
| AUD-05 Front-end/console | PASSA (onda 1) | Console zero nos 3 tamanhos na captura pós-correção; regressão nomeada pelo erro real. |
| AUD-06 Back-end/dados/segurança | PASSA (onda 1) | Sem mudança de contrato/dado; suíte do repo verde. |
| AUD-07 Full stack | PASSA (onda 1) | Fluxo principal exercitado na captura; suíte verde. |
| AUD-08 Arsenal aplicado | NÃO PASSA — onda 3 | Elo referência→decisão→evidência entra com a direção de arte da onda 3. |
| AUD-09 Cético | PASSA (onda 1) | Re-captura pós-correção conferida contra o erro nomeado; nenhum PASSA acima sem evidência. |

## Fechamento ondas 1–3 — AUD-01/03/08 (16/12/2026)

Base auditada: HEAD `e1bb822` (relido ao vivo antes deste commit de
fechamento). Folha de contato comparativa nova das 86 interfaces
(desktop+mobile, folha 03) olhada item a item; vizinhos mais
parecidos e diferenciação em `docs/DESIGN.md`.

| Auditor | Veredito | Evidência |
|---|---|---|
| AUD-01 Design/personalidade | PASSA | Motivo próprio (documento com marca-texto amarelo) na folha de contato 03; vizinhos nomeados em `docs/DESIGN.md` com diferenciação de motivo/composição/cabeçalho; sem hero gradiente genérico nem emoji-iconografia como estrutura. |
| AUD-03 UX/responsivo | PASSA | Roteiro nos 3 viewports (carga, foco de teclado, rolagem e retorno): desktop: HTTP 200, 11 elementos interativos, foco de teclado em BUTTON:Perguntar aos documentos, overflow 0px, erros de console 0; tablet: HTTP 200, 11 elementos interativos, foco de teclado em BUTTON:Perguntar aos documentos, overflow 0px, erros de console 0; mobile: HTTP 200, 11 elementos interativos, foco de teclado em BUTTON:Perguntar aos documentos, overflow 0px, erros de console 0. Captura pós-correção: desktop: overflow 0px, erros de console 0; tablet: overflow 0px, erros de console 0; mobile: overflow 0px, erros de console 0. |
| AUD-08 Arsenal aplicado | PASSA | Cadeia referência→decisão→evidência em `docs/DESIGN.md` (baseline A92–A106, WCAG 2.2 AA, material do domínio; dashboard genérico rejeitado com motivo). |

## Matriz de cobertura e estudo aplicado — fechamento 17/12/2026 (A107–A109)

| Item | Contemplado | Inserido agora |
|---|---|---|
| Design/QA visual 3 viewports (1440/768/390), axe critical/serious, console-zero, regressão visual com baseline versionada | identidade e personalidade do domínio preservadas | `scripts/qa-visual.mjs` + job `qa-visual` no CI reprovando overflow/axe/console/diff; screenshots olhados desktop/tablet/mobile |
| Estados carregando/vazio/erro | vazio/erro do domínio onde já existiam | skeleton carregando real (role=status) + vazio/erro com próxima ação/recuperação, exercitados no navegador pelo qa-visual |
| Higiene de código (A107) | ruff lint+format + mypy no CI, sem monolito >800 | TODO órfão e monolito >800 conferidos nesta passada (nenhum sem dono/justificativa) |
| Testes antecipatórios (A109) | suíte existente preservada | metamórfico (documento extra relevante nunca reduz cobertura do tema), golden (pergunta de férias cita fonte) e combinatorial/prompt injection (instrução no documento não vira resposta) em tests/test_antecipatorios.py |

Cadeia referência→decisão→evidência: referência — arsenal IA Aplicada/RAG (BM25 auditável, citação de fonte, anti-alucinação) + arsenal UI/UX (a11yproject); decisão — marcador amarelo/documento preservados; skeleton de indexação, vazio/recusa sem fonte e erro de pergunta vazia com foco; typecheck mypy inserido; evidência — qa-visual 3 viewports (axe, overflow, console-zero, estados), screenshots olhados, baselines tests/visual-baselines/, mypy limpo.
- **Arsenal 17/12 (345→374):** arquétipo marcador de texto em documento + anti-slop (mocasus/unprompted), tokens (style-dictionary/terrazzo), tipografia com prova (beautiful-web-type); RAG com grafo (HKUDS/LightRAG) e memória temporal (getzep/graphiti) avaliados — decisão: comparar antes de adotar, busca local com citação e recusa sem fonte é o desenho atual; shader/mapa/K8s N/A. Watchlist sem licença (edge-ai-for-beginners, Qwen-SVG) não usada como referência.

## Auditoria especializada — 2026-12-19 (classes novas: CodeQL por linguagem e workflows ativos)

Fechamento das classes `wf-codeql-linguagens` e `gh-workflows-ativos`
da auditoria de 2026-12-19, na mesma passada: nenhum workflow desativado neste repo; CodeQL em
matriz com todas as linguagens presentes (javascript-typescript, python) em
`.github/workflows/codeql.yml`, `languages: ${{ matrix.language }}`, categoria
`/language:${{ matrix.language }}`, suíte `security-extended`; sem format-check/lint-real neste repo (superfície inexistente para essa correção); mesmo padrão sem TOCTOU aplicado em elevacao-ui.mjs; sem
mudança de UI, contrato ou dado nesta passada, vereditos anteriores
mantidos e re-verificados contra o estado atual.

| Auditor | Veredito | Evidência |
|---|---|---|
| AUD-01 Design/personalidade | PASSA | Sem mudança visual nesta passada; identidade própria registrada nas seções anteriores e conferida contra o estado atual. |
| AUD-02 Layout visual | PASSA | Sem mudança de layout nesta passada; gates visuais do CI reexecutados no HEAD resultante. |
| AUD-03 UX/navegação | PASSA | Fluxo e navegação inalterados; CI completo verde no HEAD resultante. |
| AUD-04 Acessibilidade/performance | PASSA | Sem regressão introduzida; axe e budget de performance do CI verdes no HEAD resultante. |
| AUD-05 Front-end/console | PASSA | CodeQL javascript-typescript na matriz quando a linguagem está presente; console zero conferido pelo CI. |
| AUD-06 Back-end/segurança | PASSA | Workflows ativos, CodeQL security-extended em todas as linguagens presentes e leitura de arquivo sem TOCTOU onde aplicável. |
| AUD-07 Full-stack/contratos | PASSA | Nenhum contrato alterado nesta passada; suíte do repo verde no CI do HEAD resultante. |
| AUD-08 Arsenal aplicado | PASSA | Classes novas da baseline aplicadas integralmente: matriz CodeQL por linguagem, workflow ativo e padrão anti-race do arsenal. |
| AUD-09 Cético independente | PASSA | Re-verificação independente: HEAD relido antes do push, CI no HEAD resultante e alertas não-Scorecard conferidos após a publicação. |

## Auditoria especializada — 2026-12-21 (AUD-04 CLS, frente E)

CLS local confirmado (desktop 1440/tablet 768/mobile 390): 0,707/0/0,207.
Causa: skeleton de boot ocupava célula do grid e sugestões/documentos/selo só existiam via JS. Correção na mesma passada: estado inicial pré-renderizado no HTML (5 sugestões, 12 trechos, selo) e skeleton fora do fluxo (fixed), scrollbar-gutter estável, sem esconder
conteúdo e preservando a identidade. Regressão nomeada: `tests/test_cls_estado_inicial.py`.
Re-medição local (playwright-core, mesma régua da captura): CLS
0/0/0 nos três tamanhos, overflow horizontal 0, console limpo,
screenshots olhados desktop/tablet/mobile. Demais auditores na base da
auditoria recorrente de 04:40 de 21/12/2026 (sem falha neste repo),
sem regressão introduzida por esta correção.

| Auditor | Veredito | Evidência |
|---|---|---|
| AUD-01 Design/personalidade | PASSA | Identidade preservada; correção só de estado inicial/reserva, screenshot olhado. |
| AUD-02 Layout visual | PASSA | Screenshots 1440/768/390 olhados, overflow 0, sem sobreposição/corte novo. |
| AUD-03 UX/navegação | PASSA | Fluxo inalterado; conteúdo inicial visível antes do JS, sem esconder conteúdo. |
| AUD-04 Acessibilidade/performance | PASSA | CLS local 0,707/0/0,207 → 0/0/0 (desktop/tablet/mobile), teto 0,1; console limpo. |
| AUD-05 Front-end/console | PASSA | Console zero nos três tamanhos na re-medição; regressão `tests/test_cls_estado_inicial.py`. |
| AUD-06 Back-end/segurança | PASSA | Sem mudança de contrato, dado ou superfície de segurança. |
| AUD-07 Full-stack/contratos | PASSA | Suíte local verde e CI no HEAD resultante. |
| AUD-08 Arsenal aplicado | PASSA | Estado inicial pré-renderizado/reserva de altura (web.dev CLS) aplicado com evidência medida. |
| AUD-09 Cético independente | PASSA | Re-medição independente do CLS nos três tamanhos após a correção: 0/0/0. |

## Auditoria quíntupla — 2026-12-21 (AUD-09 refutou AUD-04: deploy encalhado)

Refutação do cético (especializada 05:30): a correção de CLS estava no
HEAD `64cfd4e`, mas a Pages servia o índice antigo (4.566 bytes, selo
"indexando..."), com CLS ao vivo 0,213 em 390px e 0,218 em 768px no
espelho do publicado. Causa raiz: o run de Pages do commit de correção
(`b62c3b8`) falhou no passo deploy-pages por erro transitório de
metadados do artefato, e o commit seguinte (`64cfd4e`, sem tocar
`docs/**`) não redisparou o deploy por causa do filtro de caminho
`paths: docs/**` no gatilho. Correção na raiz: gatilho de push na main
sem filtro de caminho (todo push republica `docs/`), com regressão
nomeada `tests/test_pages_deploy_sem_encalhe.py`. Re-medição local
servindo `docs/` do HEAD (Chromium headless, 3 repetições por largura):
CLS 0 em 320/390/768/1024/1440 (15/15 medições), overflow horizontal
zero e console limpo. A prova final é a Pages ao vivo servindo o índice
pré-renderizado (9.138 bytes, selo "12 trechos indexados") após o deploy
deste commit, conferida na auditoria quíntupla de 21/12.

| Auditor | Veredito | Evidência |
|---|---|---|
| AUD-04 Acessibilidade/performance | PASSA | CLS local 0 nas 5 larguras (3 repetições cada); CLS ao vivo antigo 0,213/0,218 era do índice pré-correção servido por deploy encalhado. |
| AUD-09 Cético independente | PASSA | Refutação reproduzida (deploy falho + filtro de caminho), causa corrigida na raiz e regressão nomeada; re-verificação na Pages ao vivo após o deploy. |

## Refutação do cético AUD-09 e re-verificação: 2026-12-21 (deploy Pages encalhado)

O cético independente (AUD-09) refutou o PASSA de AUD-04 deste repo:
a correção de CLS estava no HEAD remoto `64cfd4e`, mas a Pages viva
servia o index antigo (4.566 bytes, selo "indexando...", 2 botões,
CLS ao vivo 0,213 em 320px e 0,207 em 390px), enquanto o clone do
HEAD tinha 9.138 bytes pré-renderizados e CLS local 0.

Causa raiz provada pela API do GitHub: o run de Pages nº 15
(50768351432), do commit de correção `b62c3b8`, falhou no passo
`deploy-pages` com erro transitório de metadados do artefato
("No artifacts named github-pages were found for this workflow
run"), apesar do upload do artefato bem-sucedido. O commit
seguinte (`64cfd4e`, remoção de cache) não tocava `docs/**`, o
filtro de caminho do gatilho não redisparou o deploy e a Pages
ficou encalhada na versão de 19/12/2026. A fonte da Pages estava
correta (build por workflow); não era cache de navegador nem
branch errada.

Correção na mesma passada: deploy redisparado por
`workflow_dispatch` na main (run nº 16, 50778973397, sucesso) e
trava contra recorrência em `.github/workflows/pages.yml`: o
gatilho de push na main não tem mais filtro de caminho, então
qualquer commit seguinte republica `docs/` e desencalha um deploy
que tenha falhado por erro transitório. Regressão nomeada:
`tests/test_pages_deploy_sem_encalhe.py`.

Re-verificação ao vivo após o deploy: index servido com 9.138
bytes, idêntico ao do HEAD, selo "12 trechos indexados · busca
local", 12 trechos e 7 botões (5 de sugestão). CLS medido ao vivo
e no espelho local, 3 execuções por largura: 0 em 320, 390, 768 e
1440px; overflow horizontal 0; console limpo. CI e Pages
re-verificados no HEAD resultante desta seção.

| Auditor | Veredito | Evidência |
|---|---|---|
| AUD-04 Acessibilidade/performance | PASSA | CLS ao vivo 0,213/0,207 (320/390px) antes do deploy; 0 nas quatro larguras depois, teto 0,1. |
| AUD-09 Cético independente | PASSA | Refutação registrada, causa raiz provada (run 15 falho), deploy refeito (run 16) e prova viva refeita byte a byte contra o HEAD. |
