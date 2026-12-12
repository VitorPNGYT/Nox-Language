"""Interface pública para analisar e executar código Nox."""
from __future__ import annotations
from pathlib import Path
from typing import Callable
from .errors import ErroNox
from .interpreter import Interpretador
from .lexer import analisar_tokens
from .parser import Analisador

def executar(codigo: str, entrada: Callable[[str], str] | None = None,
             arquivo_atual: str | Path | None = None,
             observador: Callable[[dict, Interpretador], None] | None = None,
             limite_repeticoes: int = 10000,
             limite_chamadas: int = 100) -> None:
    tokens = analisar_tokens(codigo)
    comandos = Analisador(tokens).programa()
    interpretador = Interpretador(limite_repeticoes=limite_repeticoes, limite_chamadas=limite_chamadas,
                                 entrada=entrada, observador=observador)
    if arquivo_atual is not None:
        interpretador.arquivo_atual = Path(arquivo_atual).resolve()
    interpretador.executar_comandos(comandos)


def verificar_sintaxe(codigo: str) -> None:
    """Analisa um programa sem executar suas instruções."""
    Analisador(analisar_tokens(codigo)).programa()


