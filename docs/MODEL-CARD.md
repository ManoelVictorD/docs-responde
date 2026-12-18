# Model card — docs-responde (ESP-21)

RAG sobre documentos da empresa: destino do prompt declarado, minimização antes do prompt, humano no circuito.

- **Uso pretendido / fora de escopo:** conforme README; decisão sobre pessoa nunca automática sem revisão humana.
- **Dados e base legal:** texto do usuário é dado, delimitado como não confiável (prompt injection entrada+saída); minimização antes do prompt; nenhum dado além do necessário sai para o provedor configurado pelo próprio usuário.
- **Avaliação:** testes de LLM/avaliação do repositório (golden set) medem recusa sem base e citação de fonte; sem número inventado.
- **Limites/fallback:** sem base documental ou sem provedor, recusa/fallback determinístico; custo e latência por chamada são do provedor escolhido.
