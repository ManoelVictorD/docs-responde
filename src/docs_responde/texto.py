"""Normalização e tokenização de texto em português."""

from __future__ import annotations

import re
import unicodedata

_PARADAS = frozenset(
    "a o e de da do das dos em no na nos nas por pelo pela pelos pelas para com sem que se "
    "um uma uns umas ao aos a as e sao foi ser ter como mais mas ou quando muito já eu ele "
    "ela nós eles elas meu minha seu sua este esta isso esse essa aquele aquela qual quais "
    "quem onde como porque posso pode podem devo deve devem ha sobre entre ate apos "
    "antes durante tambem so apenas ainda assim entao pois logo".split()
)

_TOKEN = re.compile(r"[a-z0-9][a-z0-9\-]{1,}")
_SENTENCA = re.compile(r"(?<=[.!?])\s+(?=[A-ZÀ-Ú0-9])")


def normalizar(texto: str) -> str:
    """Minúsculas e sem acentos — para casar 'férias' com 'ferias'."""
    decomposto = unicodedata.normalize("NFKD", texto.lower())
    return "".join(c for c in decomposto if not unicodedata.combining(c))


def tokenizar(texto: str) -> list[str]:
    """Tokens significativos (sem palavras de parada, com radical leve)."""
    tokens = []
    for bruto in _TOKEN.findall(normalizar(texto)):
        if bruto in _PARADAS or len(bruto) < 3:
            continue
        tokens.append(_radical(bruto))
    return tokens


def _radical(token: str) -> str:
    """Radical leve pt-BR: aproxima plural/verbo sem dicionário externo."""
    for sufixo in ("coes", "cao", "mente", "ando", "endo", "indo", "ados", "adas", "ado", "ada"):
        if token.endswith(sufixo) and len(token) - len(sufixo) >= 4:
            return token[: -len(sufixo)]
    if token.endswith("oes") and len(token) > 5:
        return token[:-3] + "ao"
    if token.endswith("es") and len(token) > 5:
        return token[:-2]
    if token.endswith("s") and len(token) > 3:
        return token[:-1]
    return token


def sentencas(texto: str) -> list[str]:
    """Divide em sentenças preservando o texto original (para citar)."""
    limpo = re.sub(r"\s+", " ", texto).strip()
    if not limpo:
        return []
    partes = [p.strip() for p in _SENTENCA.split(limpo) if p.strip()]
    return partes or [limpo]
