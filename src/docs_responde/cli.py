"""CLI do Docs Responde: perguntar, indexar, avaliar, catalogo."""

from __future__ import annotations

import argparse
import json
import sys

from .assistente import Assistente
from .avaliacao import avaliar, carregar_casos
from .ingestao import carregar
from .validacao import EntradaInvalida

CATALOGO = """Docs Responde — assistente de IA Aplicada fundamentado nos seus documentos

Comandos:
  perguntar   Responde uma pergunta só com base nos documentos, citando a fonte
  indexar     Mostra o que seria indexado (documentos, trechos, seções)
  avaliar     Roda o conjunto dourado e mede acerto de fonte e de recusa
  catalogo    Mostra esta lista

Exemplos:
  docs-responde perguntar --docs examples/politicas "Quantos dias de férias eu tenho?"
  docs-responde perguntar --docs examples/politicas --json "Como peço reembolso?"
  docs-responde avaliar --docs examples/politicas --casos examples/avaliacao.json

Sem modelo configurado, a resposta é extrativa e local (custo zero).
Modelo opcional: DOCS_RESPONDE_PROVEDOR=ollama|generico (ver README).
"""


def _montar_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="docs-responde", description=CATALOGO)
    sub = parser.add_subparsers(dest="comando")
    for nome in ("perguntar", "indexar", "avaliar"):
        comando = sub.add_parser(nome)
        comando.add_argument("--docs", required=True, help="arquivo ou diretório de documentos")
        if nome == "perguntar":
            comando.add_argument("pergunta", help="a pergunta em português")
            comando.add_argument("--json", action="store_true", help="saída em JSON")
        if nome == "avaliar":
            comando.add_argument("--casos", required=True, help="JSON do conjunto dourado")
    sub.add_parser("catalogo")
    return parser


def main(argv: list[str] | None = None) -> int:
    args = _montar_parser().parse_args(argv)
    if args.comando in (None, "catalogo"):
        print(CATALOGO)
        return 0
    try:
        assistente = Assistente(carregar(args.docs))
        if args.comando == "indexar":
            print(json.dumps(assistente.estatisticas(), ensure_ascii=False, indent=2))
            return 0
        if args.comando == "avaliar":
            resultado = avaliar(assistente, carregar_casos(args.casos))
            print(json.dumps(resultado, ensure_ascii=False, indent=2))
            return 0 if resultado["taxa_acerto"] == 1.0 else 3
        resposta = assistente.perguntar(args.pergunta)
    except EntradaInvalida as erro:
        print(f"Erro: {erro}", file=sys.stderr)
        return 2
    if args.json:
        print(json.dumps(resposta.para_dict(), ensure_ascii=False, indent=2))
    else:
        print(resposta.texto)
        print(
            f"\n— provedor: {resposta.provedor} · confiança: {resposta.confianca:.0%}"
            f" · fontes: {len(resposta.fontes)}",
            file=sys.stderr,
        )
    return 0 if resposta.respondida else 4


if __name__ == "__main__":
    raise SystemExit(main())
