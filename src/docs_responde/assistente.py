"""Pipeline do assistente (LangChain): recuperar → fundamentar → responder.

A cadeia é um ``Runnable`` do LangChain com três etapas auditáveis:
recuperação BM25, trava anti-alucinação (cobertura mínima) e redação
(extrativa local por padrão; modelo opcional validado). Sem base nos
documentos, a resposta é uma recusa explícita — nunca uma invenção.
"""

from __future__ import annotations

from langchain_core.runnables import RunnableLambda

from . import llm
from .indice import IndiceBM25
from .modelos import Resposta, ResultadoBusca, Trecho
from .texto import sentencas, tokenizar
from .validacao import validar_pergunta

RECUSA = (
    "Não encontrei essa informação nos documentos indexados. "
    "Posso responder apenas com base no que está escrito neles — "
    "tente reformular a pergunta ou indexe o documento que trata do assunto."
)


class Assistente:
    def __init__(self, trechos: list[Trecho]) -> None:
        self.indice = IndiceBM25(trechos)
        self.cadeia = (
            RunnableLambda(self._recuperar)
            | RunnableLambda(self._fundamentar)
            | RunnableLambda(self._responder)
        )

    # -- etapas da cadeia -------------------------------------------------
    def _recuperar(self, pergunta: str) -> tuple[str, list[ResultadoBusca]]:
        return pergunta, self.indice.buscar(pergunta)

    def _fundamentar(
        self, entrada: tuple[str, list[ResultadoBusca]]
    ) -> tuple[str, list[ResultadoBusca], bool]:
        pergunta, resultados = entrada
        return pergunta, resultados, self.indice.fundamentado(pergunta, resultados)

    def _responder(self, entrada: tuple[str, list[ResultadoBusca], bool]) -> Resposta:
        pergunta, resultados, fundamentado = entrada
        if not fundamentado:
            return Resposta(
                pergunta=pergunta,
                texto=RECUSA,
                fontes=[],
                respondida=False,
                confianca=0.0,
                provedor="trava-anti-alucinacao",
                aviso="Nenhum trecho cobriu o mínimo de termos da pergunta.",
            )
        fontes = [r for r in resultados if r.relevancia >= 0.35][:3]
        cobertura = self.indice.cobertura(pergunta, resultados[0])
        confianca = round(min(1.0, 0.45 + 0.55 * cobertura), 3)
        redacao = llm.redigir(pergunta, fontes)
        if redacao is not None:
            return Resposta(
                pergunta=pergunta,
                texto=redacao,
                fontes=fontes,
                confianca=confianca,
                provedor=llm.provedor_configurado(),
            )
        return Resposta(
            pergunta=pergunta,
            texto=self._extrativo(pergunta, fontes),
            fontes=fontes,
            confianca=confianca,
            provedor="extrativo-local",
        )

    # -- redação extrativa (sem modelo, sem custo) ------------------------
    def _extrativo(self, pergunta: str, fontes: list[ResultadoBusca]) -> str:
        termos = set(tokenizar(pergunta))
        escolhidas: list[str] = []
        for resultado in fontes:
            candidatas = sentencas(resultado.trecho.texto)
            candidatas.sort(
                key=lambda s: -len(termos & set(tokenizar(s))),
            )
            for sentenca in candidatas[:2]:
                if termos & set(tokenizar(sentenca)):
                    escolhidas.append(f"{sentenca} {resultado.trecho.citacao}")
            if len(escolhidas) >= 4:
                break
        if not escolhidas:  # trecho relevante sem sentença casando: cita o início
            primeiro = fontes[0]
            resumo = sentencas(primeiro.trecho.texto)[0]
            escolhidas.append(f"{resumo} {primeiro.trecho.citacao}")
        return "\n\n".join(escolhidas[:4])

    # -- API pública --------------------------------------------------------
    def perguntar(self, pergunta: str) -> Resposta:
        return self.cadeia.invoke(validar_pergunta(pergunta))

    def estatisticas(self) -> dict:
        documentos = sorted({t.documento for t in self.indice.trechos})
        return {
            "documentos": documentos,
            "total_documentos": len(documentos),
            "total_trechos": len(self.indice),
            "secoes": sorted({t.secao for t in self.indice.trechos}),
        }
