# Arquitetura — Docs Responde

## Fluxo

```
documentos (.md/.txt)
  → ingestão: divisão por seção, com documento + seção + linhas (ingestao.py)
  → índice BM25 local, determinístico e auditável (indice.py)
  → pergunta → recuperação dos trechos mais relevantes
  → trava anti-alucinação: cobertura mínima de termos (senão, recusa)
  → redação extrativa local (padrão) OU modelo opcional validado (llm.py)
  → resposta com citação [documento · seção · linhas] em cada afirmação
```

A cadeia é um `Runnable` do LangChain (`RunnableLambda` encadeados em
`assistente.py`): recuperar → fundamentar → responder. Os trechos também
são expostos como `Document` do LangChain (`como_documentos_langchain`),
com a fonte nos metadados, para integração com outros componentes do
ecossistema.

## Decisões

- **BM25 em vez de embeddings na base**: transparente (dá para mostrar
  por que cada fonte foi escolhida), determinístico, custo zero e sem
  modelo para baixar. Para coleções grandes, o índice pode ser trocado
  por busca vetorial atrás da mesma interface `buscar()`.
- **Recusa como recurso**: a trava de cobertura mínima transforma
  "não sei" em comportamento de primeira classe — o oposto da
  alucinação confiante dos chatbots genéricos.
- **Modelo só redige, nunca decide**: quando um modelo de linguagem é
  configurado (Ollama local ou endpoint compatível), ele recebe apenas
  os trechos recuperados e a saída só é aceita se citar exclusivamente
  fontes recuperadas. Citação inventada descarta a redação inteira e a
  resposta extrativa assume.
- **Avaliação com conjunto dourado**: `examples/avaliacao.json` mede
  acerto de fonte e recusa correta; `docs-responde avaliar` reprova
  (exit 3) se a taxa cair abaixo de 100% no conjunto de exemplo.
- **Demo no navegador**: `docs/` reimplementa a mesma lógica em
  JavaScript puro (sem dependências, sem servidor), com os trechos
  destacados em amarelo — a metáfora do marca-texto da identidade.

## Segurança

Ver `THREAT-MODEL.md` na raiz: documento tratado como dado (nunca
instrução), saída do modelo validada, URL do provedor restrita a https
(http só em localhost), limites de tamanho, sem symlink para fora da
base, demo 100% client-side com CSP e texto do usuário só via
`textContent`.
