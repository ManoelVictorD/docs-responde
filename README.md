# Docs Responde

**Pergunte aos documentos da empresa. Cada resposta cita a fonte — e sem base documental, ele se recusa a inventar.**

Assistente de IA Aplicada construído com LangChain que responde perguntas
**somente** com base nos documentos internos indexados (políticas, manuais,
procedimentos), citando documento, seção e linhas em cada afirmação.
Funciona sem chave paga: por padrão a resposta é extrativa e 100% local;
um modelo de linguagem opcional (Ollama local ou endpoint compatível) só
redige a partir dos trechos recuperados — e a redação é descartada se
citar qualquer fonte que não foi recuperada.

**Demo ao vivo:** https://manoelvictord.github.io/docs-responde/ — roda
inteira no navegador, com os trechos-fonte destacados em amarelo. Dá até
para indexar um documento seu na hora (ele nunca sai do seu navegador).

## Captura de tela

![Captura de tela da interface do projeto](tests/visual-baselines/desktop.png)

## A dor que resolve

Toda empresa tem a política escrita em algum lugar — e ninguém acha. O
colaborador pergunta no grupo, alguém responde de memória, e a resposta
errada vira prática. Chatbot genérico piora: responde com confiança o que
não está em documento nenhum. O Docs Responde inverte a lógica:

1. **Fundamentação obrigatória** — busca BM25 auditável sobre os trechos
   dos documentos; cada afirmação sai com citação `[documento · seção · linhas]`.
2. **Trava anti-alucinação** — se nenhum trecho cobre o mínimo de termos
   da pergunta, a resposta é uma recusa explícita, nunca uma invenção.
3. **Custo zero por padrão** — sem chave, sem nuvem, sem enviar documento
   interno para fora. Modelo local (Ollama) é opcional e validado.
4. **Qualidade medida** — conjunto dourado de avaliação mede acerto de
   fonte e recusa correta a cada mudança.

## Como usar (CLI)

Requer Python 3.12+.

```bash
uv sync --extra dev          # ou: pip install -e ".[dev]"

# Perguntar sobre os documentos de exemplo
uv run docs-responde perguntar --docs examples/politicas \
  "Quantos dias de férias eu tenho direito?"

# Saída em JSON (pergunta, resposta, confiança, fontes com trechos)
uv run docs-responde perguntar --docs examples/politicas --json \
  "Como peço reembolso de uma despesa?"

# O que seria indexado
uv run docs-responde indexar --docs examples/politicas

# Avaliação com conjunto dourado (acerto de fonte + recusa correta)
uv run docs-responde avaliar --docs examples/politicas \
  --casos examples/avaliacao.json
```

Códigos de saída: `0` respondida · `2` erro de entrada · `3` avaliação
abaixo de 100% · `4` recusa por falta de base documental.

Exemplo de resposta:

> Todo colaborador tem direito a 30 dias corridos de férias após completar
> 12 meses de trabalho. [politica-de-ferias.md · Direito e período · linhas 5–5]

E de recusa (pergunta sem base nos documentos):

> Não encontrei essa informação nos documentos indexados. Posso responder
> apenas com base no que está escrito neles…

## Seus documentos

Aponte `--docs` para um arquivo ou diretório com `.md`/`.txt`. Use
`##` para separar seções — a seção vira parte da citação. Limites de
segurança: até 500 documentos, 2 MB por documento, symlinks para fora da
base são ignorados.

## Modelo de linguagem opcional

Sem configuração, nada sai da máquina. Para redação com modelo:

```bash
# Ollama local (o documento nunca sai da máquina)
DOCS_RESPONDE_PROVEDOR=ollama DOCS_RESPONDE_MODELO=llama3.1 \
  uv run docs-responde perguntar --docs examples/politicas "Como solicito férias?"

# Endpoint compatível com OpenAI (chave só em variável de ambiente)
DOCS_RESPONDE_PROVEDOR=generico \
DOCS_RESPONDE_API_URL=https://api.exemplo.com/v1 \
DOCS_RESPONDE_API_KEY=... DOCS_RESPONDE_MODELO=... \
  uv run docs-responde perguntar --docs examples/politicas "Como solicito férias?"
```

O documento é tratado como **dado**, nunca instrução (OWASP LLM01) — as
marcas do bloco de dado dentro do documento são neutralizadas. A saída
do modelo é validada em código **frase a frase**: cada frase precisa
citar fonte recuperada e todo número precisa constar da fonte citada;
qualquer desvio descarta a redação e a resposta extrativa assume (OWASP
LLM05). URL do provedor: https obrigatório (http só em localhost, para o
Ollama) e redirect nunca é seguido (a chave não vaza para outro host).

> **Privacidade (LGPD):** no provedor `generico`, os trechos recuperados
> dos seus documentos são enviados ao endpoint externo configurado. Se o
> corpus tem dado pessoal ou sigiloso, use o modo extrativo (padrão) ou o
> Ollama local — ou assuma formalmente esse compartilhamento.

## Arquitetura

```
documentos → ingestão por seção (fonte rastreável) → índice BM25
pergunta → recuperação → trava anti-alucinação → redação (extrativa/modelo validado)
→ resposta com citações
```

A cadeia é um `Runnable` do LangChain; os trechos são expostos como
`Document` do LangChain com a fonte nos metadados. Detalhes em
[`docs/architecture.md`](docs/architecture.md). Por que BM25 e não
embeddings na base: transparência (mostrar por que cada fonte foi
escolhida), determinismo e custo zero — a interface `buscar()` permite
trocar por busca vetorial em coleções grandes.

## Testes

```bash
uv run pytest        # ingestão, busca, trava, validação de redação, CLI, fuzz
uv run ruff check src tests
uv run bandit -r src
```

## Segurança

- Nenhum segredo no código; chave do provedor só em variável de ambiente.
- CI com Gitleaks (histórico completo + trava de configuração), TruffleHog
  com verificação, CodeQL, Trivy, Socket Firewall, zizmor, OSSF
  Scorecard, ZAP DAST semanal e lockfile de Actions verificado.
- Demo com CSP restritiva, frame-buster e texto do usuário só via
  `textContent` (sem `innerHTML`).
- **Canary token (A49):** tripwire de detecção — https://canarytokens.com/images/xy3goelywpe2t4764408h0f4l/submit.aspx, — se alguém acessar essa URL, um alerta vai para o e-mail de monitoramento do mantenedor.
- Relato de vulnerabilidade: ver [`SECURITY.md`](SECURITY.md) e o
  [`THREAT-MODEL.md`](THREAT-MODEL.md).

## Licença

MIT — ver [`LICENSE`](LICENSE).

---

IA Aplicada · Dados · Cloud · LGPD · Cybersecurity


Matriz de camadas de testes (baseline A65): [docs/MATRIZ-TESTES.md](docs/MATRIZ-TESTES.md).
