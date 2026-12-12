"""Benchmark simples para acompanhar o desempenho do interpretador Nox.

Execute na raiz do repositório com:
    python benchmarks/benchmark_nox.py
"""
from contextlib import redirect_stdout
from io import StringIO
from statistics import median
from time import perf_counter
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from noxlang import executar

ITERACOES = 10_000
REPETICOES = 5

CODIGO = f"""variavel contador = 0
enquanto contador < {ITERACOES}
    contador = contador + 1
fim
"""

tempos = []
for _ in range(REPETICOES):
    inicio = perf_counter()
    with redirect_stdout(StringIO()):
        executar(CODIGO, limite_repeticoes=ITERACOES)
    tempos.append(perf_counter() - inicio)

print(f"Iterações por execução: {ITERACOES}")
print(f"Repetições: {REPETICOES}")
print(f"Mediana: {median(tempos):.6f} segundos")
print(f"Melhor tempo: {min(tempos):.6f} segundos")
