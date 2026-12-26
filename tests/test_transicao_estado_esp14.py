"""ESP-14 (ISTQB 4.2.4): estados da resposta conforme a base documental.

Estados: respondida com citação e recusada sem base. A mesma pergunta
muda de estado quando o documento que a sustenta entra ou sai do
índice. Cobertura: 5 de 5 transições do modelo (recusada sem documento,
respondida ao indexar, recusada de novo ao retirar, pergunta fora do
tema sempre recusada e confiança zerada na recusa).
"""

from docs_responde.assistente import Assistente
from docs_responde.modelos import Trecho

FERIAS = Trecho(
    id="politica-de-ferias#1",
    documento="politica-de-ferias.md",
    secao="Direito a férias",
    texto="Cada pessoa tem direito a 30 dias de férias por ano trabalhado.",
    linha_inicio=3,
    linha_fim=3,
)
PERGUNTA = "Quantos dias de férias eu tenho direito?"
OUTRO = Trecho(
    id="politica-de-reembolso#1",
    documento="politica-de-reembolso.md",
    secao="Prazos",
    texto="O reembolso de viagem aprovada cai em cinco dias úteis.",
    linha_inicio=5,
    linha_fim=5,
)


def test_sem_documento_a_pergunta_nasce_recusada():
    resposta = Assistente([OUTRO]).perguntar(PERGUNTA)
    assert resposta.respondida is False
    assert resposta.fontes == []
    assert resposta.confianca == 0.0


def test_indexar_o_documento_muda_para_respondida_com_citacao():
    resposta = Assistente([FERIAS]).perguntar(PERGUNTA)
    assert resposta.respondida is True
    assert "30 dias" in resposta.texto
    assert "politica-de-ferias.md" in resposta.texto
    assert resposta.confianca > 0


def test_retirar_o_documento_volta_para_recusada():
    com_base = Assistente([FERIAS]).perguntar(PERGUNTA)
    sem_base = Assistente([OUTRO]).perguntar(PERGUNTA)
    assert com_base.respondida is True
    assert sem_base.respondida is False
    assert "Não encontrei" in sem_base.texto


def test_pergunta_fora_do_tema_nao_sai_do_estado_recusado():
    resposta = Assistente([FERIAS]).perguntar("Quem ganhou o campeonato de futebol?")
    assert resposta.respondida is False
    assert resposta.fontes == []
