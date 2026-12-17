"""Estados da UI (A95) — guarda; exercício real no qa-visual (CI)."""

import json
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent


def test_carregando_skeleton_removido():
    html = (RAIZ / "docs/index.html").read_text(encoding="utf-8")
    app = (RAIZ / "docs/app.js").read_text(encoding="utf-8")
    qa = json.loads((RAIZ / "scripts/qa-visual.json").read_text(encoding="utf-8"))
    assert 'data-estado="carregando"' in html
    assert "carregando" in app
    assert qa["estados"]["bloquear"]


def test_vazio_recusa_sem_fonte():
    qa = json.loads((RAIZ / "scripts/qa-visual.json").read_text(encoding="utf-8"))
    assert "Não encontrei" in qa["estados"]["vazio"]["esperarTexto"]


def test_erro_pergunta_vazia_com_recuperacao():
    app = (RAIZ / "docs/app.js").read_text(encoding="utf-8")
    qa = json.loads((RAIZ / "scripts/qa-visual.json").read_text(encoding="utf-8"))
    assert 'caixa.dataset.estado = "erro"' in app
    assert "Erro: escreva" in qa["estados"]["erro"]["esperarTexto"]
