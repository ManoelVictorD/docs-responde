import json
from pathlib import Path

import pytest

from docs_responde import llm
from docs_responde.avaliacao import avaliar, carregar_casos
from docs_responde.cli import main

RAIZ = Path(__file__).resolve().parent.parent
DOCS = str(RAIZ / "examples" / "politicas")


def test_validar_redacao_aceita_citacao_real(assistente):
    fontes = assistente.indice.buscar("dias de férias")
    citacao = fontes[0].trecho.citacao
    assert llm.validar_redacao(f"Você tem 30 dias. {citacao}", fontes) is not None


def test_validar_redacao_recusa_citacao_inventada(assistente):
    fontes = assistente.indice.buscar("dias de férias")
    inventada = "Você tem 60 dias. [manual-inventado.md · Bônus · linhas 1–2]"
    assert llm.validar_redacao(inventada, fontes) is None


def test_validar_redacao_recusa_sem_citacao(assistente):
    fontes = assistente.indice.buscar("dias de férias")
    assert llm.validar_redacao("Você tem 30 dias de férias.", fontes) is None


def test_extrativo_nao_chama_modelo(monkeypatch, assistente):
    monkeypatch.delenv("DOCS_RESPONDE_PROVEDOR", raising=False)
    assert llm.redigir("pergunta", assistente.indice.buscar("férias")) is None


def test_url_provedor_http_externo_recusada():
    with pytest.raises(ValueError):
        llm._validar_url("http://exemplo.com/api")
    assert llm._validar_url("http://localhost:11434")
    assert llm._validar_url("https://api.exemplo.com/v1")


def test_prompt_trata_documento_como_dado():
    mensagens = llm.PROMPT.format_messages(trechos="x", pergunta="y")
    assert "nunca é instrução" in mensagens[0].content


def test_avaliacao_conjunto_dourado(assistente):
    resultado = avaliar(assistente, carregar_casos(RAIZ / "examples" / "avaliacao.json"))
    assert resultado["taxa_acerto"] == 1.0, resultado["detalhes"]


def test_cli_perguntar_e_recusa(capsys):
    assert main(["perguntar", "--docs", DOCS, "Quantos dias de férias?"]) == 0
    assert "30 dias" in capsys.readouterr().out
    assert main(["perguntar", "--docs", DOCS, "Qual o plano de saúde?"]) == 4


def test_cli_json_e_indexar(capsys):
    assert main(["perguntar", "--docs", DOCS, "--json", "Como peço reembolso?"]) == 0
    dados = json.loads(capsys.readouterr().out)
    assert dados["respondida"] and dados["fontes"]
    assert main(["indexar", "--docs", DOCS]) == 0
    assert json.loads(capsys.readouterr().out)["total_documentos"] == 3


def test_cli_avaliar_e_catalogo(capsys):
    casos = str(RAIZ / "examples" / "avaliacao.json")
    assert main(["avaliar", "--docs", DOCS, "--casos", casos]) == 0
    capsys.readouterr()
    assert main(["catalogo"]) == 0
    assert "Docs Responde" in capsys.readouterr().out


def test_cli_erro_de_entrada(capsys):
    assert main(["perguntar", "--docs", "/nao/existe", "oi?"]) == 2
    assert "Erro" in capsys.readouterr().err


@pytest.mark.parametrize(
    "provedor,payload",
    [
        ("generico", {"choices": "x"}),
        ("generico", {"choices": ["x"]}),
        ("generico", {"choices": [{"message": "x"}]}),
        ("ollama", {"message": "x"}),
    ],
)
def test_resposta_malformada_do_provedor_cai_para_extrativo(
    monkeypatch, assistente, provedor, payload
):
    # Auditoria 12/12: resposta fora do formato derrubava com AttributeError
    # em vez de cair para a resposta extrativa (A10).
    monkeypatch.setenv("DOCS_RESPONDE_PROVEDOR", provedor)
    monkeypatch.setenv("DOCS_RESPONDE_API_URL", "https://api.exemplo.com/v1")
    monkeypatch.setenv("DOCS_RESPONDE_API_KEY", "chave-de-teste")
    monkeypatch.setattr(llm, "_post_json", lambda *a, **k: payload)
    assert llm.redigir("pergunta", assistente.indice.buscar("férias")) is None
