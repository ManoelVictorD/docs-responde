"""Ingestão e divisão (chunking) de documentos com fonte rastreável.

Cada trecho guarda documento, seção e linhas de origem — é isso que
permite citar a fonte em toda resposta e recusar quando não há base.
Usa o ``Document`` do LangChain como formato de intercâmbio.
"""

from __future__ import annotations

import re
from pathlib import Path

from langchain_core.documents import Document

from .modelos import Trecho
from .validacao import ler_documento, resolver_documentos

_HEADING = re.compile(r"^(#{1,6})\s+(.+?)\s*$")
_TAMANHO_MAX_TRECHO = 900  # caracteres por trecho
_SOBREPOSICAO = 1  # parágrafo repetido entre trechos vizinhos


def _secoes(texto: str) -> list[tuple[str, int, list[tuple[int, str]]]]:
    """Divide em (seção, linha_inicial, [(linha, parágrafo), ...])."""
    secoes: list[tuple[str, int, list[tuple[int, str]]]] = []
    titulo, inicio, paragrafos = "início", 1, []
    atual: list[str] = []
    linha_atual = 1

    def fechar_paragrafo() -> None:
        nonlocal atual
        if atual:
            paragrafos.append((linha_atual, " ".join(atual)))
            atual = []

    for numero, linha in enumerate(texto.splitlines(), start=1):
        cabecalho = _HEADING.match(linha)
        if cabecalho:
            fechar_paragrafo()
            if paragrafos:
                secoes.append((titulo, inicio, paragrafos))
            titulo, inicio, paragrafos = cabecalho.group(2).strip(), numero, []
            continue
        if not linha.strip():
            fechar_paragrafo()
            continue
        if not atual:
            linha_atual = numero
        atual.append(linha.strip().lstrip("-*• ").strip())
    fechar_paragrafo()
    if paragrafos:
        secoes.append((titulo, inicio, paragrafos))
    return secoes


def dividir_documento(nome: str, texto: str) -> list[Trecho]:
    """Divide um documento em trechos citáveis (seção + linhas)."""
    base = Path(nome).stem
    trechos: list[Trecho] = []
    for secao, _inicio, paragrafos in _secoes(texto):
        janela: list[tuple[int, str]] = []
        tamanho = 0
        for linha, paragrafo in paragrafos:
            if janela and tamanho + len(paragrafo) > _TAMANHO_MAX_TRECHO:
                trechos.append(_montar(base, nome, secao, janela, len(trechos)))
                janela = janela[-_SOBREPOSICAO:]
                tamanho = sum(len(p) for _, p in janela)
            janela.append((linha, paragrafo))
            tamanho += len(paragrafo)
        if janela:
            trechos.append(_montar(base, nome, secao, janela, len(trechos)))
    return trechos


def _montar(base, nome, secao, janela, indice) -> Trecho:
    texto = "\n".join(p for _, p in janela)
    return Trecho(
        id=f"{base}#{indice}",
        documento=nome,
        secao=secao,
        texto=texto,
        linha_inicio=janela[0][0],
        linha_fim=janela[-1][0],
    )


def carregar(caminho: str | Path) -> list[Trecho]:
    """Carrega arquivo ou diretório e devolve todos os trechos indexáveis."""
    trechos: list[Trecho] = []
    for arquivo in resolver_documentos(caminho):
        trechos.extend(dividir_documento(arquivo.name, ler_documento(arquivo)))
    if not trechos:
        from .validacao import EntradaInvalida

        raise EntradaInvalida("Os documentos não têm texto aproveitável.")
    return trechos


def como_documentos_langchain(trechos: list[Trecho]) -> list[Document]:
    """Expõe os trechos como ``Document`` do LangChain (metadados = fonte)."""
    return [
        Document(
            page_content=t.texto,
            metadata={
                "id": t.id,
                "documento": t.documento,
                "secao": t.secao,
                "linhas": [t.linha_inicio, t.linha_fim],
            },
        )
        for t in trechos
    ]
