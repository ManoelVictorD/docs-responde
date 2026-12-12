"""Avaliação com conjunto dourado: medir antes de afirmar.

Cada caso traz a pergunta, o documento esperado (ou ``null`` quando a
resposta correta é recusar) e termos que a resposta precisa conter.
Métricas: acerto de fonte, recusa correta e presença de citação.
"""

from __future__ import annotations

import json
from pathlib import Path

from .assistente import Assistente
from .validacao import EntradaInvalida


def carregar_casos(caminho: str | Path) -> list[dict]:
    arquivo = Path(caminho)
    if not arquivo.is_file():
        raise EntradaInvalida(f"Arquivo de avaliação não encontrado: {caminho}")
    try:
        casos = json.loads(arquivo.read_text(encoding="utf-8"))
    except json.JSONDecodeError as erro:
        raise EntradaInvalida(f"JSON de avaliação inválido: {erro.msg}") from erro
    if not isinstance(casos, list) or not casos:
        raise EntradaInvalida("O conjunto dourado precisa ser uma lista não vazia.")
    for caso in casos:
        if not isinstance(caso, dict) or not str(caso.get("pergunta", "")).strip():
            raise EntradaInvalida("Cada caso precisa de uma 'pergunta'.")
    return casos


def avaliar(assistente: Assistente, casos: list[dict]) -> dict:
    detalhes = []
    for caso in casos:
        resposta = assistente.perguntar(str(caso["pergunta"]))
        esperado = caso.get("documento_esperado")
        if esperado is None:
            acertou = not resposta.respondida
            motivo = "recusou corretamente" if acertou else "respondeu sem base"
        else:
            documentos = [f.trecho.documento for f in resposta.fontes]
            termos_ok = all(
                termo.lower() in resposta.texto.lower() for termo in caso.get("termos", [])
            )
            acertou = resposta.respondida and esperado in documentos and termos_ok
            motivo = "fonte e termos corretos" if acertou else f"fontes: {documentos}"
        detalhes.append(
            {
                "pergunta": caso["pergunta"],
                "acertou": acertou,
                "motivo": motivo,
                "respondida": resposta.respondida,
                "com_citacao": "[" in resposta.texto and "]" in resposta.texto,
            }
        )
    total = len(detalhes)
    acertos = sum(1 for d in detalhes if d["acertou"])
    return {
        "total_casos": total,
        "acertos": acertos,
        "taxa_acerto": round(acertos / total, 3) if total else 0.0,
        "detalhes": detalhes,
    }
