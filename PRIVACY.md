# Privacidade — Docs Responde

- **Telemetria de terceiros: nenhuma.** Sem analytics, pixel ou fonte
  externa rastreável na demonstração.
- **Dado local fica local.** O que a interface guarda no navegador
  (localStorage/IndexedDB, quando usa) serve só ao funcionamento no
  próprio dispositivo, com expiração e caminho de apagar/exportar na
  própria interface quando há dado do usuário.
- **Minimização:** só o campo necessário à tarefa; nada de CPF, senha
  ou dado sensível em log, URL ou armazenamento em claro.
- **Base legal e finalidade:** execução da tarefa pedida pelo usuário;
  nenhum compartilhamento com terceiros além do serviço que o próprio
  usuário configurar explicitamente.
- **Direitos:** apagar os dados locais do navegador encerra o
  tratamento local; dúvidas pelo canal do SECURITY.md.

## IA Aplicada — destino do prompt (ESP-13/21)

O texto enviado ao modelo vai somente ao provedor que o próprio usuário configurar (local ou terceiro declarado na configuração), minimizado antes do prompt, tratado como dado não confiável e com humano no circuito para qualquer decisão sobre pessoa. Registro de decisão sem o conteúdo sensível.
## Registro das operações (art. 37, ESP-13, 2026-12-26)

Conferido em `src/docs_responde/` (`ingestao.py`, `indice.py`,
`assistente.py`, `llm.py`): por padrão tudo é local e extrativo; modelo
externo só entra se quem opera configurar provedor e chave próprios.

| Operação | Dados | Finalidade | Base legal | Compartilhamento | Retenção e medidas |
|---|---|---|---|---|---|
| Indexar documentos | Texto das políticas e manuais que a empresa entrega | Permitir busca com citação | Legítimo interesse ou execução de contrato de quem opera (art. 7º, V e IX) | Nenhum no modo local | Índice fica na máquina de quem opera; trechos guardam documento, seção e linhas |
| Responder pergunta | Pergunta digitada e trechos recuperados | Responder citando a fonte ou recusar sem base | Tarefa pedida por quem pergunta (art. 7º, V) | Nenhum no modo extrativo local | Sem histórico persistido pela ferramenta |
| Redigir com modelo opcional | Pergunta e trechos citados, só com provedor configurado | Melhorar a redação mantendo a citação | Configuração expressa de quem opera | Provedor escolhido por quem opera, com URL validada e sem redirecionamento | Redação validada contra as fontes antes de exibir |

Quem controla os documentos é a empresa que opera a ferramenta; este
repositório não recebe documento nem pergunta de ninguém. Documento com
dado pessoal exige que a empresa registre a própria operação.
