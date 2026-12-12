import pytest

from docs_responde.ingestao import como_documentos_langchain, dividir_documento
from docs_responde.texto import normalizar, sentencas, tokenizar
from docs_responde.validacao import EntradaInvalida, resolver_documentos, validar_pergunta


def test_normalizar_remove_acentos():
    assert normalizar("Férias e Reembolso") == "ferias e reembolso"


def test_tokenizar_remove_paradas_e_aproxima_plural():
    tokens = tokenizar("Quais são os dias de férias?")
    assert "dia" in tokens
    assert "feria" in tokens or "ferias" in tokens
    assert "quais" not in tokens


def test_sentencas_preserva_original():
    assert sentencas("Primeira frase. Segunda frase!") == ["Primeira frase.", "Segunda frase!"]


def test_dividir_por_secao_com_linhas():
    trechos = dividir_documento(
        "doc.md", "# Título\n\n## Seção A\n\nTexto um.\n\n## Seção B\n\nTexto dois.\n"
    )
    secoes = [t.secao for t in trechos]
    assert "Seção A" in secoes and "Seção B" in secoes
    assert all(t.linha_inicio >= 1 for t in trechos)
    assert trechos[0].citacao.startswith("[doc.md")


def test_dividir_documento_longo_gera_varios_trechos():
    texto = "# Doc\n\n## S\n\n" + "\n\n".join(
        f"Parágrafo {i} " + "conteúdo " * 60 for i in range(8)
    )
    assert len(dividir_documento("doc.md", texto)) > 2


def test_documentos_langchain_tem_fonte_nos_metadados(trechos):
    documentos = como_documentos_langchain(trechos)
    assert documentos[0].metadata["documento"].endswith(".md")
    assert documentos[0].page_content


def test_validar_pergunta_vazia_e_longa():
    with pytest.raises(EntradaInvalida):
        validar_pergunta("   ")
    with pytest.raises(EntradaInvalida):
        validar_pergunta("x" * 3000)


def test_resolver_inexistente_e_sem_documentos(tmp_path):
    with pytest.raises(EntradaInvalida):
        resolver_documentos(tmp_path / "nada")
    (tmp_path / "foto.png").write_bytes(b"\x89PNG")
    with pytest.raises(EntradaInvalida):
        resolver_documentos(tmp_path)


def test_resolver_ignora_symlink_para_fora(tmp_path):
    fora = tmp_path.parent / "fora-secreto.md"
    fora.write_text("# segredo\n\nconteúdo", encoding="utf-8")
    dentro = tmp_path / "docs"
    dentro.mkdir()
    (dentro / "ok.md").write_text("# ok\n\nconteúdo válido aqui", encoding="utf-8")
    (dentro / "link.md").symlink_to(fora)
    nomes = [p.name for p in resolver_documentos(dentro)]
    assert nomes == ["ok.md"]
