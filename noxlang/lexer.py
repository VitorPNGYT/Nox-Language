"""Analisador léxico da linguagem Nox."""
from __future__ import annotations
import ast
import re
from dataclasses import dataclass
from .errors import ErroNox

@dataclass(slots=True)
class Token:
    tipo: str
    valor: object
    linha: int


TOKEN_RE = re.compile(
    r'(?P<ESPACO>[ \t]+)'
    r'|(?P<TEXTO>"(?:\\.|[^"\\])*"|\'(?:\\.|[^\'\\])*\')'
    r'|(?P<NUMERO>\d+(?:\.\d+)?)'
    r'|(?P<OPERADOR>==|!=|<=|>=|[+\-*/%<>=()\[\],{}:.])'
    r'|(?P<IDENT>[^\W\d]\w*)'
    r'|(?P<COMENTARIO>\#.*)',
    re.UNICODE,
)


def analisar_tokens(codigo: str) -> list[Token]:
    tokens: list[Token] = []
    for numero_linha, linha in enumerate(codigo.splitlines(), start=1):
        pos = 0
        while pos < len(linha):
            resultado = TOKEN_RE.match(linha, pos)
            if not resultado:
                raise ErroNox(f"Linha {numero_linha}: caractere inesperado {linha[pos]!r}.")
            tipo = resultado.lastgroup
            valor = resultado.group()
            pos = resultado.end()
            if tipo in ("ESPACO", "COMENTARIO"):
                if tipo == "COMENTARIO":
                    break
                continue
            if tipo == "TEXTO":
                try:
                    valor = ast.literal_eval(valor)
                except (SyntaxError, ValueError):
                    raise ErroNox(f"Linha {numero_linha}: texto inválido.")
            elif tipo == "NUMERO":
                valor = float(valor) if "." in valor else int(valor)
            elif tipo == "IDENT" and valor in ("verdadeiro", "falso"):
                tipo, valor = "BOOLEANO", valor == "verdadeiro"
            tokens.append(Token(tipo, valor, numero_linha))
        tokens.append(Token("NOVA_LINHA", "\n", numero_linha))
    tokens.append(Token("FIM_ARQUIVO", None, len(codigo.splitlines()) + 1))
    return tokens


