"""Terminal interativo da Nox (REPL)."""
from __future__ import annotations

from .errors import ErroNox
from .interpreter import Interpretador
from .lexer import analisar_tokens
from .parser import Analisador


def iniciar_repl() -> None:
    """Inicia uma sessão interativa com variáveis persistentes."""
    interpretador = Interpretador()
    buffer: list[str] = []
    from . import __version__
    print(f"Nox {__version__}. Digite :ajuda para comandos ou :sair para encerrar.")
    while True:
        prompt = "...> " if buffer else "nox> "
        try:
            linha = input(prompt)
        except (EOFError, KeyboardInterrupt):
            print()
            break
        if not buffer and linha.strip() == ":sair":
            break
        if not buffer and linha.strip() == ":ajuda":
            print("Digite instruções Nox. Blocos classe/funcao/se/enquanto/para aceitam várias linhas e terminam com 'fim'.")
            print("Comandos: :ajuda, :sair")
            continue
        buffer.append(linha)
        codigo = "\n".join(buffer)
        try:
            comandos = Analisador(analisar_tokens(codigo)).programa()
        except ErroNox as erro:
            if "esperado 'fim'" in str(erro):
                continue
            print(f"Erro Nox: {erro}")
            buffer.clear()
            continue
        try:
            interpretador.executar_comandos(comandos)
        except ErroNox as erro:
            print(f"Erro Nox: {erro}")
        buffer.clear()
