"""Verificação rápida da Nox para execução no Android/Pydroid 3.

Abra este arquivo no Pydroid 3 e pressione Executar. Nenhum pacote externo
é necessário. Cada cenário deve terminar com [OK].
"""
from contextlib import redirect_stdout
from io import StringIO

from noxlang import executar


CENARIOS = [
    (
        "Sintaxe básica",
        'variavel nome = "Nox"\nmostrar("Olá, " + nome)',
        ["Olá, Nox"],
    ),
    (
        "Funções e listas",
        """funcao dobro(valor)
    retornar valor * 2
fim
variavel numeros = [2, 4]
adicionar(numeros, dobro(3))
mostrar(tamanho(numeros))
mostrar(numeros[2])""",
        ["3", "6"],
    ),
    (
        "Dicionários",
        """variavel pessoa = {"nome": "Nox", "nivel": 1}
pessoa["nivel"] = 2
mostrar(pessoa["nome"])
mostrar(pessoa["nivel"])""",
        ["Nox", "2"],
    ),
    (
        "Classes e objetos",
        """classe Jogador
    funcao iniciar(self, nome)
        self.nome = nome
    fim
    funcao apresentar(self)
        retornar self.nome
    fim
fim
variavel jogador = Jogador("Sonic")
mostrar(jogador.apresentar())""",
        ["Sonic"],
    ),
]


def main():
    falhas = 0
    print("=== Verificação da Nox ===")
    for nome, codigo, esperado in CENARIOS:
        saida = StringIO()
        try:
            with redirect_stdout(saida):
                executar(codigo)
            obtido = saida.getvalue().strip().splitlines()
            if obtido != esperado:
                falhas += 1
                print(f"[FALHA] {nome}: esperado {esperado}, recebido {obtido}")
            else:
                print(f"[OK] {nome}")
        except Exception as erro:
            falhas += 1
            print(f"[FALHA] {nome}: {erro}")
    if falhas:
        print(f"Resultado: {falhas} cenário(s) falharam.")
        raise SystemExit(1)
    print(f"Resultado: todos os {len(CENARIOS)} cenários passaram.")


if __name__ == "__main__":
    main()
