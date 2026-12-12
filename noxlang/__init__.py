"""Núcleo modular da linguagem Nox."""

__version__ = "0.3.0.dev0"
from .errors import ErroNox, RetornoNox
from .lexer import Token, analisar_tokens
from .parser import Analisador
from .interpreter import Interpretador
from .runtime import executar, verificar_sintaxe

__all__ = [
    "__version__", "ErroNox", "RetornoNox", "Token", "analisar_tokens",
    "Analisador", "Interpretador", "executar", "verificar_sintaxe",
]
