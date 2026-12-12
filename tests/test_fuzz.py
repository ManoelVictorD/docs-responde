"""Fuzzing (baseline A46): entrada aleatória nunca quebra o assistente."""

import random
import string

from docs_responde.ingestao import dividir_documento
from docs_responde.texto import tokenizar
from docs_responde.validacao import EntradaInvalida


def test_fuzz_perguntas_aleatorias(assistente):
    rng = random.Random(42)
    alfabeto = string.printable + "áéíóúçãõ"
    for _ in range(300):
        pergunta = "".join(rng.choice(alfabeto) for _ in range(rng.randint(1, 300)))
        try:
            resposta = assistente.perguntar(pergunta)
        except EntradaInvalida:
            continue
        assert isinstance(resposta.texto, str) and resposta.texto
        if resposta.respondida:
            assert resposta.fontes  # nunca responde sem fonte


def test_fuzz_documentos_aleatorios():
    rng = random.Random(7)
    for _ in range(200):
        texto = "\n".join(
            "".join(rng.choice(string.printable) for _ in range(rng.randint(0, 120)))
            for _ in range(rng.randint(0, 40))
        )
        trechos = dividir_documento("fuzz.md", texto)
        assert all(t.documento == "fuzz.md" for t in trechos)
        tokenizar(texto)
