"""Compatibilidade e interface de linha de comando da Nox."""
from __future__ import annotations
import sys
from pathlib import Path
from noxlang import __version__
from noxlang.errors import ErroNox, RetornoNox
from noxlang.lexer import Token, analisar_tokens
from noxlang.parser import Analisador
from noxlang.interpreter import Interpretador
from noxlang.runtime import executar, verificar_sintaxe
from noxlang.repl import iniciar_repl


class PararDepuracao(Exception):
    """Sinaliza encerramento solicitado no depurador."""


def criar_observador():
    continuar = False

    def observar(comando, interpretador):
        nonlocal continuar
        if continuar:
            return
        print(f"\\n[linha {comando['linha']}] {comando['tipo']}")
        while True:
            opcao = input("[Enter] próximo | c continuar | v variáveis | q sair > ").strip().lower()
            if opcao == "":
                return
            if opcao == "c":
                continuar = True
                return
            if opcao == "v":
                print(interpretador.variaveis)
                continue
            if opcao == "q":
                raise PararDepuracao()
            print("Comando não reconhecido.")

    return observar


def main() -> int:
    if len(sys.argv) == 2 and sys.argv[1] == "--versao":
        print(f"Nox {__version__}")
        return 0
    if len(sys.argv) == 2 and sys.argv[1] == "--interativo":
        iniciar_repl()
        return 0
    verificar = len(sys.argv) == 3 and sys.argv[1] == "--verificar"
    depurar = len(sys.argv) == 3 and sys.argv[1] == "--depurar"
    if len(sys.argv) != 2 and not verificar and not depurar:
        print("Uso: python nox.py [--verificar|--depurar] caminho/do/arquivo.nox")
        return 2
    caminho = sys.argv[2] if verificar or depurar else sys.argv[1]
    try:
        with open(caminho, "r", encoding="utf-8") as arquivo:
            codigo = arquivo.read()
            if verificar:
                verificar_sintaxe(codigo)
                print("Sintaxe válida.")
            elif depurar:
                executar(codigo, arquivo_atual=caminho, observador=criar_observador())
            else:
                executar(codigo, arquivo_atual=caminho)
    except PararDepuracao:
        print("Depuração encerrada.")
        return 0
    except OSError as erro:
        print(f"Erro ao abrir arquivo: {erro}", file=sys.stderr)
        return 1
    except ErroNox as erro:
        print(f"Erro Nox: {erro}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
