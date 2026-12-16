"""Regressão design 16/12/2026: título 'Docs Responde' riscado/cortado.

O .marcador usava gradiente parcial (transparente até 55%) com texto
escuro sobre o cabeçalho escuro: o topo das letras sumia. Marca-texto
integral (fundo amarelo inteiro, texto escuro) é legível nos 3 tamanhos.
"""

from pathlib import Path

CSS = (Path(__file__).resolve().parents[1] / "docs" / "styles.css").read_text(encoding="utf-8")


def test_marcador_integral_sem_gradiente_parcial():
    linha = next(item for item in CSS.splitlines() if item.startswith(".marcador"))
    assert "linear-gradient" not in linha
    assert "background: var(--marcador)" in linha
    assert "color: var(--tinta)" in linha
