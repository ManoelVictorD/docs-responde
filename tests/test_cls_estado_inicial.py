"""Regressão CLS (AUD-04, 21/12/2026): CLS local 0,707/0/0,207 porque o
skeleton de boot ocupava célula do grid e o estado inicial (sugestões,
documentos, selo) só existia via JS. Correção: estado inicial
pré-renderizado no HTML e skeleton fora do fluxo (fixed)."""

from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent


def test_cls_skeleton_fora_do_fluxo():
    css = (RAIZ / "docs/styles.css").read_text(encoding="utf-8")
    assert ".estado-carregando{position:fixed" in css
    assert "scrollbar-gutter:stable" in css


def test_cls_estado_inicial_pre_renderizado():
    html = (RAIZ / "docs/index.html").read_text(encoding="utf-8")
    assert html.count('class="trecho"') == 12
    assert "12 trechos indexados" in html
    sugestoes = html.split('id="sugestoes"', 1)[1].split("</div>", 1)[0]
    assert sugestoes.count("<button") == 5
