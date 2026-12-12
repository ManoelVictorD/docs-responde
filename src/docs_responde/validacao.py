"""Validação de entrada — toda entrada externa é não confiável (A9/A10)."""

from __future__ import annotations

from pathlib import Path

MAX_CARACTERES_DOCUMENTO = 2_000_000
MAX_DOCUMENTOS = 500
MAX_CARACTERES_PERGUNTA = 2_000
EXTENSOES = {".txt", ".md", ".markdown"}


class EntradaInvalida(ValueError):
    """Erro de entrada com mensagem segura para mostrar ao usuário."""


def validar_pergunta(pergunta: str) -> str:
    limpa = " ".join(str(pergunta).split())
    if not limpa:
        raise EntradaInvalida("A pergunta está vazia.")
    if len(limpa) > MAX_CARACTERES_PERGUNTA:
        raise EntradaInvalida(
            f"Pergunta longa demais (máximo {MAX_CARACTERES_PERGUNTA} caracteres)."
        )
    return limpa


def resolver_documentos(caminho: str | Path) -> list[Path]:
    """Resolve arquivo ou diretório, barrando path traversal e extensões ruins."""
    base = Path(caminho).expanduser()
    if not base.exists():
        raise EntradaInvalida(f"Caminho não encontrado: {caminho}")
    if base.is_file():
        candidatos = [base]
    elif base.is_dir():
        raiz = base.resolve()
        candidatos = []
        for item in sorted(base.rglob("*")):
            if item.is_symlink() or not item.is_file():
                continue  # nunca seguir symlink para fora da base
            if item.resolve().is_relative_to(raiz):
                candidatos.append(item)
    else:
        raise EntradaInvalida(f"Caminho não é arquivo nem diretório: {caminho}")
    documentos = [c for c in candidatos if c.suffix.lower() in EXTENSOES]
    if not documentos:
        raise EntradaInvalida("Nenhum documento .txt/.md encontrado no caminho informado.")
    if len(documentos) > MAX_DOCUMENTOS:
        raise EntradaInvalida(f"Documentos demais (máximo {MAX_DOCUMENTOS}).")
    return documentos


def ler_documento(caminho: Path) -> str:
    # Leitura limitada: nunca carregar o arquivo inteiro antes do teto
    # (um arquivo gigante esgotaria a memória antes da recusa — A10/A20).
    with caminho.open("rb") as arquivo:
        dados = arquivo.read(MAX_CARACTERES_DOCUMENTO + 1)
    if len(dados) > MAX_CARACTERES_DOCUMENTO:
        raise EntradaInvalida(
            f"{caminho.name}: documento grande demais (máximo {MAX_CARACTERES_DOCUMENTO} bytes)."
        )
    if b"\x00" in dados:
        raise EntradaInvalida(f"{caminho.name}: parece arquivo binário, não texto.")
    return dados.decode("utf-8", errors="replace")
