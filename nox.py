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

def main() -> int:
    if len(sys.argv) == 2 and sys.argv[1] == "--versao":
        print(f"Nox {__version__}")
        return 0
    if len(sys.argv) == 2 and sys.argv[1] == "--interativo":
        iniciar_repl()
        return 0
    verificar = len(sys.argv) == 3 and sys.argv[1] == "--verificar"
    if len(sys.argv) != 2 and not verificar:
        print("Uso: python nox.py [--verificar] caminho/do/arquivo.nox")
        return 2
    caminho = sys.argv[2] if verificar else sys.argv[1]
    try:
        with open(caminho, "r", encoding="utf-8") as arquivo:
            codigo = arquivo.read()
            if verificar:
                verificar_sintaxe(codigo)
                print("Sintaxe válida.")
            else:
                executar(codigo, arquivo_atual=caminho)
    except OSError as erro:
        print(f"Erro ao abrir arquivo: {erro}", file=sys.stderr)
        return 1
    except ErroNox as erro:
        print(f"Erro Nox: {erro}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
