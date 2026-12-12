"""Modelos de dados do Docs Responde."""

from __future__ import annotations

from dataclasses import dataclass, field


@dataclass(frozen=True)
class Trecho:
    """Um pedaço indexável de um documento, com a fonte rastreável."""

    id: str  # ex.: "politica-ferias#2"
    documento: str  # nome do arquivo de origem
    secao: str  # título da seção (heading) ou "início"
    texto: str
    linha_inicio: int
    linha_fim: int

    @property
    def citacao(self) -> str:
        return f"[{self.documento} · {self.secao} · linhas {self.linha_inicio}–{self.linha_fim}]"


@dataclass(frozen=True)
class ResultadoBusca:
    trecho: Trecho
    pontuacao: float  # BM25 bruto
    relevancia: float  # 0..1, normalizada pelo melhor resultado
    termos: tuple[str, ...]  # termos da pergunta encontrados no trecho


@dataclass
class Resposta:
    pergunta: str
    texto: str
    fontes: list[ResultadoBusca] = field(default_factory=list)
    respondida: bool = True  # False = recusou por falta de base documental
    confianca: float = 0.0  # 0..1
    provedor: str = "extrativo-local"
    aviso: str = ""

    def para_dict(self) -> dict:
        return {
            "pergunta": self.pergunta,
            "resposta": self.texto,
            "respondida": self.respondida,
            "confianca": round(self.confianca, 3),
            "provedor": self.provedor,
            "aviso": self.aviso,
            "fontes": [
                {
                    "id": r.trecho.id,
                    "documento": r.trecho.documento,
                    "secao": r.trecho.secao,
                    "linhas": [r.trecho.linha_inicio, r.trecho.linha_fim],
                    "citacao": r.trecho.citacao,
                    "relevancia": round(r.relevancia, 3),
                    "trecho": r.trecho.texto,
                }
                for r in self.fontes
            ],
        }
