from docs_responde.indice import IndiceBM25


def test_responde_com_citacao_da_fonte_certa(assistente):
    resposta = assistente.perguntar("Quantos dias de férias eu tenho direito?")
    assert resposta.respondida
    assert "30 dias" in resposta.texto
    assert "politica-de-ferias.md" in resposta.texto  # citação no texto
    assert resposta.fontes[0].trecho.documento == "politica-de-ferias.md"
    assert resposta.confianca > 0.5


def test_limite_alimentacao(assistente):
    resposta = assistente.perguntar("Qual o limite de alimentação em viagem?")
    assert resposta.respondida and "120 reais" in resposta.texto


def test_senha_minima(assistente):
    resposta = assistente.perguntar("Qual o tamanho mínimo da senha corporativa?")
    assert resposta.respondida and "14 caracteres" in resposta.texto


def test_recusa_sem_base_documental(assistente):
    resposta = assistente.perguntar("Qual é o plano de saúde oferecido pela empresa?")
    assert not resposta.respondida
    assert resposta.fontes == []
    assert "Não encontrei" in resposta.texto


def test_recusa_pergunta_fora_do_tema(assistente):
    assert not assistente.perguntar("Quem ganhou o campeonato de futebol ontem?").respondida


def test_toda_resposta_respondida_tem_citacao(assistente):
    for pergunta in [
        "Como peço reembolso?",
        "Como solicito férias?",
        "O que fazer em caso de phishing?",
    ]:
        resposta = assistente.perguntar(pergunta)
        if resposta.respondida:
            assert "[" in resposta.texto and "linhas" in resposta.texto


def test_busca_ordena_por_relevancia(trechos):
    indice = IndiceBM25(trechos)
    resultados = indice.buscar("reembolso nota fiscal comprovante")
    assert resultados
    assert resultados[0].trecho.documento == "politica-de-reembolso.md"
    assert resultados[0].relevancia == 1.0


def test_cobertura_e_trava(trechos):
    indice = IndiceBM25(trechos)
    resultados = indice.buscar("astronauta foguete lunar")
    assert not indice.fundamentado("astronauta foguete lunar", resultados)


def test_estatisticas(assistente):
    stats = assistente.estatisticas()
    assert stats["total_documentos"] == 3
    assert stats["total_trechos"] >= 10


def test_para_dict_serializavel(assistente):
    dados = assistente.perguntar("Como peço reembolso?").para_dict()
    assert dados["fontes"] and dados["fontes"][0]["citacao"].startswith("[")
