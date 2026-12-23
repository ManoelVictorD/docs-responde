# Produto - Docs Responde



## Persona
Quem sente a dor que este projeto resolve, no contexto de uso real
descrito no README. Sem persona inventada além do uso documentado.

## Métrica de sucesso
A tarefa principal conclui sem erro e sem vazamento: suíte verde,
console limpo, demonstração abrindo e fluxo principal executável de
ponta a ponta por um usuário novo seguindo o "Como usar".

## Critérios de aceite
- Fluxo principal funciona como documentado, com estados de erro claros.
- Nenhum dado sai do dispositivo/serviço sem necessidade declarada
  (ver PRIVACY.md quando aplicável).
- Acessível por teclado, com foco visível e movimento reduzido.
- Regressão coberta por teste automatizado no CI.

## Árvore de oportunidade e solução (OST)

- **Resultado:** colaborador encontra a regra escrita da empresa em
  segundos, com citação conferível, e recebe recusa honesta quando o
  documento não cobre a pergunta.
- **North Star (registrada nesta passada, sem telemetria afirmada):**
  perguntas respondidas com citação de documento, seção e linhas, sem
  nenhuma afirmação sem base. É definição registrada a partir da métrica
  de sucesso acima; nenhum valor é afirmado sem medição correspondente.
- **Oportunidades (dor real):**
  1. A política existe, mas ninguém acha onde está escrita.
  2. Resposta de memória no grupo vira prática errada.
  3. Chatbot genérico responde com confiança o que não está em
     documento nenhum.
  4. Documento interno não pode vazar para nuvem de terceiro só para
     responder uma dúvida simples.
- **Soluções comparadas:**
  | Solução | Decisão | Motivo |
  |---|---|---|
  | Busca BM25 auditável com citação por afirmação | Adotada | Cada resposta pode ser conferida no trecho original |
  | Recusa explícita sem base documental mínima | Adotada | Recusar é melhor que inventar regra interna |
  | Modelo de linguagem em nuvem como padrão | Descartada | Envia documento interno para fora e quebra a promessa local |
  | Indexação automática de e-mail e chat da empresa | Adiada | Amplia superfície de vazamento antes de provar o núcleo documental |
- **Teste de suposição:** hipótese de que a citação visível faz a pessoa
  confiar mais na resposta e conferir o trecho antes de agir. Limiar
  declarado como hipótese antes de medir: pelo menos 8 em cada 10
  respostas do conjunto dourado acertam a fonte, e nenhuma resposta sem
  base deixa de ser recusa.

## Classificação de Kano

Origem: hipótese fundamentada no uso documentado neste repositório, sem
amostra de usuários. Nenhum coeficiente é afirmado; coeficiente só entra
com o par de perguntas funcional e disfuncional aplicado a amostra real.
Regra: funcionalidade Obrigatória incompleta reprova o lançamento.

| Funcionalidade | Classe | Justificativa |
|---|---|---|
| Citação de documento, seção e linhas em cada afirmação | Obrigatória | Sem citação, a resposta é indistinguível de invenção |
| Recusa explícita quando falta base documental | Obrigatória | Inventar política interna causa erro operacional e jurídico |
| Resposta extrativa local sem chave paga | Obrigatória | É a promessa de custo zero e de documento que não sai da máquina |
| Qualidade da busca BM25 sobre os trechos | Unidimensional | Quanto melhor o trecho recuperado, mais útil e confiável a resposta |
| Conjunto dourado de avaliação a cada mudança | Unidimensional | Acerto de fonte e recusa correta medidos aumentam a confiança de quem implanta |
| Descarte da redação do modelo se citar fonte não recuperada | Atrativa | Trava anti-alucinação que a pessoa nem sabia que precisava |
| Indexar documento próprio no navegador, sem sair dele | Atrativa | Testar com o documento real na hora, sem upload, surpreende |
| Saída em JSON pela linha de comando | Indiferente | Essencial para integrar, invisível para quem só pergunta |
| Limites de 500 documentos e 2 MB por documento | Indiferente | Proteção necessária que não aparece no uso comum |
| Envio dos documentos para modelo em nuvem por padrão | Reversa | Quebra a privacidade que é o motivo de escolher esta ferramenta |
