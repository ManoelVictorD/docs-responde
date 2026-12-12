from pathlib import Path

import pytest

from docs_responde import Assistente, carregar

EXEMPLOS = Path(__file__).resolve().parent.parent / "examples" / "politicas"


@pytest.fixture(scope="session")
def trechos():
    return carregar(EXEMPLOS)


@pytest.fixture(scope="session")
def assistente(trechos):
    return Assistente(trechos)
