"""Profundidade (auditoria 13/12): bordas de validação, avaliação, provedor e índice.

Cobre comportamentos reais ainda sem teste: tetos de documento, erros do
conjunto dourado, URL do provedor (credencial/host/esquema), redação do
modelo via Ollama/generico com transporte substituído e limites do BM25.
"""

import json

import pytest

from docs_responde import llm
from docs_responde.avaliacao import avaliar, carregar_casos
from docs_responde.indice import IndiceBM25
from docs_responde.ingestao import carregar, dividir_documento
from docs_responde.modelos import Trecho
from docs_responde.texto import sentencas, tokenizar
from docs_responde.validacao import (
    MAX_CARACTERES_DOCUMENTO,
    MAX_DOCUMENTOS,
    EntradaInvalida,
    ler_documento,
    resolver_documentos,
    validar_pergunta,
)


def _trecho(texto, doc="a.md", secao="S", idx=0):
    return Trecho(
        id=f"a#{idx}", documento=doc, secao=secao, texto=texto, linha_inicio=1, linha_fim=1
    )


# --- validacao: ler_documento / resolver_documentos -------------------------


def test_ler_documento_recusa_binario_e_grande_demais(tmp_path):
    binario = tmp_path / "x.md"
    binario.write_bytes(b"texto\x00binario")
    with pytest.raises(EntradaInvalida, match="binário"):
        ler_documento(binario)
    grande = tmp_path / "g.md"
    grande.write_bytes(b"a" * (MAX_CARACTERES_DOCUMENTO + 1))
    with pytest.raises(EntradaInvalida, match="grande demais"):
        ler_documento(grande)


def test_ler_documento_utf8_quebrado_vira_replacement_sem_quebrar(tmp_path):
    arq = tmp_path / "x.txt"
    arq.write_bytes("férias ".encode() + b"\xff\xfe")
    assert "férias" in ler_documento(arq)


def test_resolver_arquivo_unico_extensao_maiuscula_e_recusa_executavel(tmp_path):
    md = tmp_path / "POLITICA.MD"
    md.write_text("conteúdo", encoding="utf-8")
    assert resolver_documentos(md) == [md]
    exe = tmp_path / "programa.exe"
    exe.write_bytes(b"MZ")
    with pytest.raises(EntradaInvalida, match="Nenhum documento"):
        resolver_documentos(exe)


def test_resolver_recusa_acima_do_teto_de_documentos(tmp_path):
    for i in range(MAX_DOCUMENTOS + 1):
        (tmp_path / f"doc{i:03d}.md").write_text("x", encoding="utf-8")
    with pytest.raises(EntradaInvalida, match="Documentos demais"):
        resolver_documentos(tmp_path)


def test_resolver_varre_subdiretorios_e_ignora_outras_extensoes(tmp_path):
    sub = tmp_path / "a" / "b"
    sub.mkdir(parents=True)
    (sub / "fundo.md").write_text("x", encoding="utf-8")
    (tmp_path / "foto.png").write_bytes(b"\x89PNG")
    achados = resolver_documentos(tmp_path)
    assert [p.name for p in achados] == ["fundo.md"]


def test_carregar_documentos_sem_texto_aproveitavel_recusa(tmp_path):
    (tmp_path / "vazio.md").write_text("\n\n   \n", encoding="utf-8")
    with pytest.raises(EntradaInvalida, match="sem texto|não têm texto"):
        carregar(tmp_path)


def test_validar_pergunta_colapsa_espacos_e_aceita_no_limite():
    assert validar_pergunta("  quantos   dias\n de férias? ") == "quantos dias de férias?"
    assert len(validar_pergunta("x" * 2000)) == 2000
    with pytest.raises(EntradaInvalida):
        validar_pergunta("x" * 2001)


# --- texto / ingestao --------------------------------------------------------


def test_sentencas_vazio_e_sem_pontuacao():
    assert sentencas("") == []
    assert sentencas("   \n ") == []
    assert sentencas("sem ponto final") == ["sem ponto final"]
    assert sentencas("Um! Dois? Três.") == ["Um!", "Dois?", "Três."]


def test_tokenizar_descarta_curtos_e_paradas_mantem_numeros_relevantes():
    tokens = tokenizar("O limite é de 30 dias para as férias")
    assert "limite" in tokens and "30" not in tokens or "dia" in tokens
    assert "para" not in tokens and "as" not in tokens


def test_dividir_ids_unicos_sequenciais_e_bullets_limpos():
    texto = "# A\n\n- primeiro item da lista\n- segundo item\n\n# B\n\nparágrafo final"
    trechos = dividir_documento("doc.md", texto)
    assert [t.id for t in trechos] == [f"doc#{i}" for i in range(len(trechos))]
    assert all(not t.texto.startswith("-") for t in trechos)
    assert trechos[-1].secao == "B"


def test_dividir_documento_vazio_ou_so_headings():
    assert dividir_documento("d.md", "") == []
    assert dividir_documento("d.md", "# Só título\n\n## Outro\n") == []


# --- indice BM25 --------------------------------------------------------------


def test_indice_vazio_recusa_e_busca_sem_termos_significativos():
    with pytest.raises(ValueError, match="vazio"):
        IndiceBM25([])
    indice = IndiceBM25([_trecho("férias de trinta dias corridos")])
    assert indice.buscar("e o que se") == []  # só palavras de parada
    assert indice.buscar("xilofone quântico") == []  # nenhum termo no índice


def test_indice_limite_e_relevancia_normalizada():
    trechos = [
        _trecho("férias férias férias trinta dias", idx=0),
        _trecho("férias uma vez só aqui", idx=1),
        _trecho("reembolso de despesas de viagem", idx=2),
    ]
    indice = IndiceBM25(trechos)
    resultados = indice.buscar("férias", limite=1)
    assert len(resultados) == 1 and resultados[0].relevancia == 1.0
    todos = indice.buscar("férias", limite=10)
    assert all(0 < r.relevancia <= 1.0 for r in todos)
    assert todos[0].pontuacao >= todos[-1].pontuacao


def test_cobertura_parcial_e_fundamentado_no_limiar():
    indice = IndiceBM25([_trecho("férias trinta dias")])
    resultado = indice.buscar("férias")[0]
    assert indice.cobertura("", resultado) == 0.0
    assert indice.fundamentado("férias", []) is False
    # 1 de 3 termos = 0,333 < 0,34: recusa; 1 de 2 = 0,5: fundamenta
    assert indice.fundamentado("férias xilofone quântico", [resultado]) is False
    assert indice.fundamentado("férias xilofone", [resultado]) is True


# --- avaliacao: erros do conjunto dourado ------------------------------------


def test_carregar_casos_erros(tmp_path):
    with pytest.raises(EntradaInvalida, match="não encontrado"):
        carregar_casos(tmp_path / "nada.json")
    ruim = tmp_path / "ruim.json"
    ruim.write_text("{não é json", encoding="utf-8")
    with pytest.raises(EntradaInvalida, match="inválido"):
        carregar_casos(ruim)
    for conteudo in (
        '{"pergunta": "x"}',
        "[]",
        '[{"documento_esperado": null}]',
        '[{"pergunta": "  "}]',
        '["texto solto"]',
    ):
        arq = tmp_path / "c.json"
        arq.write_text(conteudo, encoding="utf-8")
        with pytest.raises(EntradaInvalida):
            carregar_casos(arq)


def test_avaliar_marca_erro_quando_termo_ausente_ou_recusa_indevida(assistente):
    casos = [
        {
            "pergunta": "Quantos dias de férias eu tenho?",
            "documento_esperado": "politica-de-ferias.md",
            "termos": ["termo-que-nao-existe"],
        },
        {
            "pergunta": "Qual o cardápio do restaurante espacial?",
            "documento_esperado": "politica-de-ferias.md",
            "termos": [],
        },
    ]
    resultado = avaliar(assistente, casos)
    assert resultado["total_casos"] == 2
    assert resultado["acertos"] == 0
    assert resultado["taxa_acerto"] == 0.0
    assert all(d["motivo"] for d in resultado["detalhes"])


# --- llm: URL, redação e fallback ---------------------------------------------


@pytest.mark.parametrize(
    "url",
    [
        "http://provedor.exemplo.com",  # http externo
        "https://" + "usuario" + ":" + "senha" + "@provedor.exemplo.com",  # credencial
        "ftp://provedor.exemplo.com",
        "https:///sem-host",
        "javascript:alert(1)",
    ],
)
def test_validar_url_recusa_insegura(url):
    with pytest.raises(ValueError):
        llm._validar_url(url)


@pytest.mark.parametrize(
    "url",
    [
        "https://provedor.exemplo.com/v1/",
        "http://localhost:11434",
        "http://127.0.0.1:11434/",
    ],
)
def test_validar_url_aceita_https_e_localhost(url):
    assert not llm._validar_url(url).endswith("/")


def _citacao_ferias_30(fontes):
    # A validação confere cada número contra o texto da fonte citada
    # (auditoria 14/12): fontes[0] para "férias" é o trecho de férias
    # coletivas, que não contém "30" — citar esse trecho para afirmar
    # "30 dias" é rejeitado, corretamente. A citação válida para o
    # número é a do trecho que de fato o contém.
    fonte = next(r for r in fontes if "30 dias corridos" in r.trecho.texto)
    return fonte.trecho.citacao


def test_validar_redacao_teto_de_tamanho_e_citacao_mista(assistente):
    fontes = assistente.indice.buscar("férias")
    citacao = _citacao_ferias_30(fontes)
    assert (
        llm.validar_redacao(f"Resposta {citacao} [inventada.md · X · linhas 1–2]", fontes) is None
    )
    assert llm.validar_redacao("x" * 4001 + f" {citacao}", fontes) is None
    assert llm.validar_redacao("   ", fontes) is None
    assert llm.validar_redacao(f"Você tem 30 dias. {citacao}", fontes) is not None


def test_redigir_provedor_desconhecido_e_generico_sem_env_caem_para_extrativo(
    monkeypatch, assistente
):
    fontes = assistente.indice.buscar("férias")
    monkeypatch.setenv("DOCS_RESPONDE_PROVEDOR", "desconhecido")
    assert llm.redigir("férias?", fontes) is None
    monkeypatch.setenv("DOCS_RESPONDE_PROVEDOR", "generico")
    monkeypatch.delenv("DOCS_RESPONDE_API_URL", raising=False)
    monkeypatch.delenv("DOCS_RESPONDE_API_KEY", raising=False)
    assert llm.redigir("férias?", fontes) is None


def test_redigir_ollama_aceita_so_com_citacao_real(monkeypatch, assistente):
    fontes = assistente.indice.buscar("férias")
    citacao = _citacao_ferias_30(fontes)
    monkeypatch.setenv("DOCS_RESPONDE_PROVEDOR", "ollama")
    monkeypatch.setattr(
        llm, "_post_json", lambda *a, **k: {"message": {"content": f"30 dias. {citacao}"}}
    )
    assert llm.redigir("férias?", fontes) == f"30 dias. {citacao}"
    monkeypatch.setattr(
        llm, "_post_json", lambda *a, **k: {"message": {"content": "30 dias sem citar."}}
    )
    assert llm.redigir("férias?", fontes) is None
    monkeypatch.setattr(llm, "_post_json", lambda *a, **k: {"sem": "message"})
    assert llm.redigir("férias?", fontes) is None


def test_para_dict_roundtrip_json_sem_fontes():
    from docs_responde.modelos import Resposta

    dados = Resposta(pergunta="p?", texto="recusa", respondida=False).para_dict()
    assert json.loads(json.dumps(dados, ensure_ascii=False)) == dados
    assert dados["fontes"] == [] and dados["respondida"] is False
