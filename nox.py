"""Interpretador da linguagem Nox (versao 0.1.0).

Recursos: mostrar, variavel, atribuicao, se/senao/fim,
enquanto/fim, numeros, textos, operadores e logica booleana.
"""

from __future__ import annotations

import ast
import re
import sys
from dataclasses import dataclass


class ErroNox(Exception):
    """Erro apresentado ao programador Nox."""


@dataclass
class Token:
    tipo: str
    valor: object
    linha: int


TOKEN_RE = re.compile(
    r'(?P<ESPACO>[ \t]+)'
    r'|(?P<TEXTO>"(?:\\.|[^"\\])*"|\'(?:\\.|[^\'\\])*\')'
    r'|(?P<NUMERO>\d+(?:\.\d+)?)'
    r'|(?P<OPERADOR>==|!=|<=|>=|[+\-*/%<>=()])'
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
            elif tipo == "IDENT":
                if valor in ("verdadeiro", "falso"):
                    tipo, valor = "BOOLEANO", valor == "verdadeiro"
            tokens.append(Token(tipo, valor, numero_linha))
        tokens.append(Token("NOVA_LINHA", "\n", numero_linha))
    tokens.append(Token("FIM_ARQUIVO", None, len(codigo.splitlines()) + 1))
    return tokens


class Analisador:
    def __init__(self, tokens: list[Token]):
        self.tokens = tokens
        self.pos = 0

    @property
    def atual(self) -> Token:
        return self.tokens[self.pos]

    def avancar(self) -> Token:
        token = self.atual
        if token.tipo != "FIM_ARQUIVO":
            self.pos += 1
        return token

    def aceitar(self, valor: object) -> bool:
        if self.atual.valor == valor:
            self.avancar()
            return True
        return False

    def exigir(self, valor: object, mensagem: str) -> Token:
        if self.atual.valor != valor:
            raise ErroNox(f"Linha {self.atual.linha}: {mensagem}")
        return self.avancar()

    def pular_linhas(self) -> None:
        while self.atual.tipo == "NOVA_LINHA":
            self.avancar()

    def fim_da_linha(self) -> None:
        if self.atual.tipo not in ("NOVA_LINHA", "FIM_ARQUIVO"):
            raise ErroNox(f"Linha {self.atual.linha}: conteúdo inesperado no fim da instrução.")
        self.pular_linhas()

    def programa(self, parar_em: tuple[str, ...] = ()) -> list[dict]:
        comandos = []
        self.pular_linhas()
        while self.atual.tipo != "FIM_ARQUIVO" and self.atual.valor not in parar_em:
            comandos.append(self.instrucao())
            self.pular_linhas()
        return comandos

    def instrucao(self) -> dict:
        token = self.atual
        if token.tipo == "IDENT" and token.valor == "mostrar":
            self.avancar()
            self.exigir("(", "esperado '(' depois de mostrar.")
            valor = self.expressao()
            self.exigir(")", "esperado ')' depois do valor.")
            self.fim_da_linha()
            return {"tipo": "mostrar", "valor": valor, "linha": token.linha}

        if token.tipo == "IDENT" and token.valor == "variavel":
            self.avancar()
            nome = self.exigir_identificador("esperado nome da variável.")
            self.exigir("=", "esperado '=' na declaração.")
            valor = self.expressao()
            self.fim_da_linha()
            return {"tipo": "declarar", "nome": nome.valor, "valor": valor, "linha": token.linha}

        if token.tipo == "IDENT" and token.valor == "se":
            self.avancar()
            condicao = self.expressao()
            self.fim_da_linha()
            entao = self.programa(("senao", "fim"))
            senao = []
            if self.aceitar("senao"):
                self.fim_da_linha()
                senao = self.programa(("fim",))
            self.exigir("fim", "esperado 'fim' para encerrar o bloco se.")
            self.fim_da_linha()
            return {"tipo": "se", "condicao": condicao, "entao": entao, "senao": senao, "linha": token.linha}

        if token.tipo == "IDENT" and token.valor == "enquanto":
            self.avancar()
            condicao = self.expressao()
            self.fim_da_linha()
            corpo = self.programa(("fim",))
            self.exigir("fim", "esperado 'fim' para encerrar o enquanto.")
            self.fim_da_linha()
            return {"tipo": "enquanto", "condicao": condicao, "corpo": corpo, "linha": token.linha}

        if token.tipo == "IDENT":
            nome = self.avancar()
            self.exigir("=", "comando desconhecido. Para atribuir, use nome = valor.")
            valor = self.expressao()
            self.fim_da_linha()
            return {"tipo": "atribuir", "nome": nome.valor, "valor": valor, "linha": nome.linha}

        raise ErroNox(f"Linha {token.linha}: instrução inválida.")

    def exigir_identificador(self, mensagem: str) -> Token:
        if self.atual.tipo != "IDENT":
            raise ErroNox(f"Linha {self.atual.linha}: {mensagem}")
        return self.avancar()

    # Analisador de expressões com precedência de operadores.
    PRECEDENCIA = {
        "ou": 1, "e": 2,
        "==": 3, "!=": 3, "<": 3, ">": 3, "<=": 3, ">=": 3,
        "+": 4, "-": 4,
        "*": 5, "/": 5, "%": 5,
    }

    def expressao(self, minimo: int = 1) -> dict:
        token = self.avancar()
        if token.tipo in ("NUMERO", "TEXTO", "BOOLEANO"):
            esquerda = {"tipo": "literal", "valor": token.valor, "linha": token.linha}
        elif token.tipo == "IDENT" and token.valor == "nao":
            esquerda = {"tipo": "unario", "operador": "nao", "valor": self.expressao(6), "linha": token.linha}
        elif token.valor in ("-", "+"):
            esquerda = {"tipo": "unario", "operador": token.valor, "valor": self.expressao(6), "linha": token.linha}
        elif token.valor == "(":
            esquerda = self.expressao()
            self.exigir(")", "esperado ')' na expressão.")
        elif token.tipo == "IDENT":
            esquerda = {"tipo": "variavel", "nome": token.valor, "linha": token.linha}
        else:
            raise ErroNox(f"Linha {token.linha}: expressão inválida.")

        while True:
            operador = self.atual.valor
            precedencia = self.PRECEDENCIA.get(operador, 0)
            if precedencia < minimo:
                break
            op = self.avancar()
            direita = self.expressao(precedencia + 1)
            esquerda = {"tipo": "binario", "esquerda": esquerda, "operador": op.valor,
                        "direita": direita, "linha": op.linha}
        return esquerda


class Interpretador:
    def __init__(self, limite_repeticoes: int = 10000):
        self.variaveis: dict[str, object] = {}
        self.limite_repeticoes = limite_repeticoes

    def avaliar(self, no: dict):
        tipo = no["tipo"]
        if tipo == "literal":
            return no["valor"]
        if tipo == "variavel":
            nome = no["nome"]
            if nome not in self.variaveis:
                raise ErroNox(f"Linha {no['linha']}: variável '{nome}' não foi definida.")
            return self.variaveis[nome]
        if tipo == "unario":
            valor = self.avaliar(no["valor"])
            if no["operador"] == "nao":
                return not self.booleano(valor, no["linha"])
            if not isinstance(valor, (int, float)) or isinstance(valor, bool):
                raise ErroNox(f"Linha {no['linha']}: sinal exige um número.")
            return -valor if no["operador"] == "-" else valor
        if tipo == "binario":
            a = self.avaliar(no["esquerda"])
            op = no["operador"]
            if op == "e":
                return self.booleano(a, no["linha"]) and self.booleano(self.avaliar(no["direita"]), no["linha"])
            if op == "ou":
                return self.booleano(a, no["linha"]) or self.booleano(self.avaliar(no["direita"]), no["linha"])
            b = self.avaliar(no["direita"])
            try:
                if op == "+": return a + b
                if op == "-": return a - b
                if op == "*": return a * b
                if op == "/":
                    if b == 0: raise ErroNox(f"Linha {no['linha']}: divisão por zero.")
                    return a / b
                if op == "%":
                    if b == 0: raise ErroNox(f"Linha {no['linha']}: divisão por zero.")
                    return a % b
                if op == "==": return a == b
                if op == "!=": return a != b
                if op == "<": return a < b
                if op == ">": return a > b
                if op == "<=": return a <= b
                if op == ">=": return a >= b
            except TypeError:
                raise ErroNox(f"Linha {no['linha']}: tipos incompatíveis na operação.")
        raise ErroNox("Erro interno ao avaliar expressão.")

    @staticmethod
    def booleano(valor, linha: int) -> bool:
        if not isinstance(valor, bool):
            raise ErroNox(f"Linha {linha}: a condição precisa ser verdadeiro ou falso.")
        return valor

    def executar_comandos(self, comandos: list[dict]) -> None:
        for comando in comandos:
            tipo = comando["tipo"]
            linha = comando["linha"]
            if tipo == "mostrar":
                print(self.avaliar(comando["valor"]))
            elif tipo == "declarar":
                nome = comando["nome"]
                if nome in self.variaveis:
                    raise ErroNox(f"Linha {linha}: variável '{nome}' já foi declarada.")
                self.variaveis[nome] = self.avaliar(comando["valor"])
            elif tipo == "atribuir":
                nome = comando["nome"]
                if nome not in self.variaveis:
                    raise ErroNox(f"Linha {linha}: variável '{nome}' não foi definida.")
                self.variaveis[nome] = self.avaliar(comando["valor"])
            elif tipo == "se":
                condicao = self.booleano(self.avaliar(comando["condicao"]), linha)
                self.executar_comandos(comando["entao"] if condicao else comando["senao"])
            elif tipo == "enquanto":
                ciclos = 0
                while self.booleano(self.avaliar(comando["condicao"]), linha):
                    ciclos += 1
                    if ciclos > self.limite_repeticoes:
                        raise ErroNox(f"Linha {linha}: limite de repetições atingido.")
                    self.executar_comandos(comando["corpo"])


def executar(codigo: str) -> None:
    tokens = analisar_tokens(codigo)
    comandos = Analisador(tokens).programa()
    Interpretador().executar_comandos(comandos)


def main() -> int:
    if len(sys.argv) != 2:
        print("Uso: python nox.py caminho/do/arquivo.nox")
        return 2
    caminho = sys.argv[1]
    try:
        with open(caminho, "r", encoding="utf-8") as arquivo:
            executar(arquivo.read())
    except OSError as erro:
        print(f"Erro ao abrir arquivo: {erro}", file=sys.stderr)
        return 1
    except ErroNox as erro:
        print(f"Erro Nox: {erro}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
