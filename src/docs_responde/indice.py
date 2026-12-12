"""Índice BM25 local — busca fundamentada sem custo e sem chave paga.

BM25 (o mesmo ranking dos motores de busca clássicos) sobre os trechos:
transparente, determinístico e auditável — dá para mostrar exatamente
por que cada fonte foi escolhida, o que um embedding opaco não permite
na demo. O limiar de recusa é a trava anti-alucinação: sem trecho com
cobertura mínima dos termos da pergunta, o assistente se recusa a
responder em vez de inventar.
"""

from __future__ import annotations

import math
from collections import Counter

from .modelos import ResultadoBusca, Trecho
from .texto import tokenizar

_K1 = 1.5
_B = 0.75
# Fração mínima dos termos significativos da pergunta que o melhor
# trecho precisa cobrir para a resposta ser considerada fundamentada.
COBERTURA_MINIMA = 0.34


class IndiceBM25:
    def __init__(self, trechos: list[Trecho]) -> None:
        if not trechos:
            raise ValueError("Índice vazio: nenhum trecho para indexar.")
        self.trechos = trechos
        self._tokens = [tokenizar(f"{t.secao} {t.texto}") for t in trechos]
        self._frequencias = [Counter(toks) for toks in self._tokens]
        self._tamanhos = [max(len(toks), 1) for toks in self._tokens]
        self._media = sum(self._tamanhos) / len(self._tamanhos)
        documentos_com_termo: Counter[str] = Counter()
        for freq in self._frequencias:
            documentos_com_termo.update(freq.keys())
        total = len(trechos)
        self._idf = {
            termo: math.log(1 + (total - n + 0.5) / (n + 0.5))
            for termo, n in documentos_com_termo.items()
        }

    def __len__(self) -> int:
        return len(self.trechos)

    def buscar(self, pergunta: str, limite: int = 4) -> list[ResultadoBusca]:
        termos = list(dict.fromkeys(tokenizar(pergunta)))
        if not termos:
            return []
        pontuados: list[tuple[float, int, tuple[str, ...]]] = []
        for indice, freq in enumerate(self._frequencias):
            pontos = 0.0
            encontrados = []
            for termo in termos:
                ocorrencias = freq.get(termo, 0)
                if not ocorrencias:
                    continue
                encontrados.append(termo)
                denominador = ocorrencias + _K1 * (
                    1 - _B + _B * self._tamanhos[indice] / self._media
                )
                pontos += self._idf.get(termo, 0.0) * (ocorrencias * (_K1 + 1)) / denominador
            if pontos > 0:
                pontuados.append((pontos, indice, tuple(encontrados)))
        pontuados.sort(key=lambda item: (-item[0], item[1]))
        if not pontuados:
            return []
        melhor = pontuados[0][0]
        return [
            ResultadoBusca(
                trecho=self.trechos[indice],
                pontuacao=pontos,
                relevancia=pontos / melhor,
                termos=encontrados,
            )
            for pontos, indice, encontrados in pontuados[:limite]
        ]

    def cobertura(self, pergunta: str, resultado: ResultadoBusca) -> float:
        """Fração dos termos significativos da pergunta cobertos pelo trecho."""
        termos = set(tokenizar(pergunta))
        if not termos:
            return 0.0
        return len(termos & set(resultado.termos)) / len(termos)

    def fundamentado(self, pergunta: str, resultados: list[ResultadoBusca]) -> bool:
        """Trava anti-alucinação: só responde com base documental mínima."""
        if not resultados:
            return False
        return self.cobertura(pergunta, resultados[0]) >= COBERTURA_MINIMA
