"""Interpretador da linguagem Nox (versao 0.2.0).

Recursos: funcoes, retorno, listas, entrada de dados, variaveis,
condicoes, repeticoes, operadores e funcoes internas.
"""

from __future__ import annotations

import ast
import re
import sys
from pathlib import Path
from dataclasses import dataclass
from typing import Callable


class ErroNox(Exception):
    """Erro apresentado ao programador Nox."""


class RetornoNox(Exception):
    """Controle interno para encerrar uma funcao com um valor."""


@dataclass
class Token:
    tipo: str
    valor: object
    linha: int


TOKEN_RE = re.compile(
    r'(?P<ESPACO>[ \t]+)'
    r'|(?P<TEXTO>"(?:\\.|[^"\\])*"|\'(?:\\.|[^\'\\])*\')'
    r'|(?P<NUMERO>\d+(?:\.\d+)?)'
    r'|(?P<OPERADOR>==|!=|<=|>=|[+\-*/%<>=()\[\],])'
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


class Analisador:
    PRECEDENCIA = {
        "ou": 1, "e": 2,
        "==": 3, "!=": 3, "<": 3, ">": 3, "<=": 3, ">=": 3,
        "+": 4, "-": 4,
        "*": 5, "/": 5, "%": 5,
    }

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

    def exigir_identificador(self, mensagem: str) -> Token:
        if self.atual.tipo != "IDENT":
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

        if token.tipo == "IDENT" and token.valor == "importar":
            self.avancar()
            caminho = self.avancar()
            if caminho.tipo != "TEXTO" or not isinstance(caminho.valor, str):
                raise ErroNox(f"Linha {token.linha}: importar exige o caminho de um arquivo entre aspas.")
            self.fim_da_linha()
            return {"tipo": "importar", "caminho": caminho.valor, "linha": token.linha}

        if token.tipo == "IDENT" and token.valor == "variavel":
            self.avancar()
            nome = self.exigir_identificador("esperado nome da variável.")
            self.exigir("=", "esperado '=' na declaração.")
            valor = self.expressao()
            self.fim_da_linha()
            return {"tipo": "declarar", "nome": nome.valor, "valor": valor, "linha": token.linha}

        if token.tipo == "IDENT" and token.valor == "funcao":
            self.avancar()
            nome = self.exigir_identificador("esperado nome da função.")
            self.exigir("(", "esperado '(' depois do nome da função.")
            parametros = []
            if self.atual.valor != ")":
                while True:
                    parametro = self.exigir_identificador("esperado nome de parâmetro.")
                    if parametro.valor in parametros:
                        raise ErroNox(f"Linha {parametro.linha}: parâmetro repetido.")
                    parametros.append(parametro.valor)
                    if not self.aceitar(","):
                        break
            self.exigir(")", "esperado ')' depois dos parâmetros.")
            self.fim_da_linha()
            corpo = self.programa(("fim",))
            self.exigir("fim", "esperado 'fim' para encerrar a função.")
            self.fim_da_linha()
            return {"tipo": "funcao", "nome": nome.valor, "parametros": parametros,
                    "corpo": corpo, "linha": token.linha}

        if token.tipo == "IDENT" and token.valor == "retornar":
            self.avancar()
            valor = None
            if self.atual.tipo not in ("NOVA_LINHA", "FIM_ARQUIVO"):
                valor = self.expressao()
            self.fim_da_linha()
            return {"tipo": "retornar", "valor": valor, "linha": token.linha}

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
            return {"tipo": "se", "condicao": condicao, "entao": entao,
                    "senao": senao, "linha": token.linha}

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
            if self.aceitar("["):
                indice = self.expressao()
                self.exigir("]", "esperado ']' depois do índice.")
                self.exigir("=", "esperado '=' para alterar um item da lista.")
                valor = self.expressao()
                self.fim_da_linha()
                return {"tipo": "atribuir_indice", "nome": nome.valor, "indice": indice,
                        "valor": valor, "linha": nome.linha}
            if self.atual.valor == "(":
                self.pos -= 1
                expressao = self.expressao()
                if expressao["tipo"] != "chamada":
                    raise ErroNox(f"Linha {nome.linha}: expressão não pode ser usada como instrução.")
                self.fim_da_linha()
                return {"tipo": "expressao", "valor": expressao, "linha": nome.linha}
            self.exigir("=", "comando desconhecido. Para atribuir, use nome = valor.")
            valor = self.expressao()
            self.fim_da_linha()
            return {"tipo": "atribuir", "nome": nome.valor, "valor": valor, "linha": nome.linha}

        raise ErroNox(f"Linha {token.linha}: instrução inválida.")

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
        elif token.valor == "[":
            itens = []
            if self.atual.valor != "]":
                while True:
                    itens.append(self.expressao())
                    if not self.aceitar(","):
                        break
            self.exigir("]", "esperado ']' depois dos itens.")
            esquerda = {"tipo": "lista", "itens": itens, "linha": token.linha}
        elif token.tipo == "IDENT":
            esquerda = {"tipo": "variavel", "nome": token.valor, "linha": token.linha}
        else:
            raise ErroNox(f"Linha {token.linha}: expressão inválida.")

        while True:
            if self.atual.valor == "(":
                if 7 < minimo:
                    break
                self.avancar()
                argumentos = []
                if self.atual.valor != ")":
                    while True:
                        argumentos.append(self.expressao())
                        if not self.aceitar(","):
                            break
                self.exigir(")", "esperado ')' depois dos argumentos.")
                esquerda = {"tipo": "chamada", "alvo": esquerda, "argumentos": argumentos,
                            "linha": token.linha}
                continue
            if self.atual.valor == "[":
                if 7 < minimo:
                    break
                self.avancar()
                indice = self.expressao()
                self.exigir("]", "esperado ']' depois do índice.")
                esquerda = {"tipo": "indice", "lista": esquerda, "indice": indice,
                            "linha": token.linha}
                continue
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
    def __init__(self, limite_repeticoes: int = 10000,
                 entrada: Callable[[str], str] | None = None):
        self.variaveis: dict[str, object] = {}
        self.globais = self.variaveis
        self.funcoes: dict[str, dict] = {}
        self.limite_repeticoes = limite_repeticoes
        self.entrada = entrada if entrada is not None else input
        self.profundidade = 0
        self.nomes_locais: set[str] = set()
        self.limite_chamadas = 100
        self.arquivo_atual: Path | None = None
        self.modulos_carregados: set[Path] = set()
        self.modulos_carregando: set[Path] = set()

    def avaliar(self, no: dict):
        tipo = no["tipo"]
        linha = no["linha"]
        if tipo == "literal":
            return no["valor"]
        if tipo == "lista":
            return [self.avaliar(item) for item in no["itens"]]
        if tipo == "variavel":
            nome = no["nome"]
            if nome not in self.variaveis:
                raise ErroNox(f"Linha {linha}: variável '{nome}' não foi definida.")
            return self.variaveis[nome]
        if tipo == "indice":
            lista = self.avaliar(no["lista"])
            indice = self.indice(self.avaliar(no["indice"]), linha)
            if not isinstance(lista, list):
                raise ErroNox(f"Linha {linha}: o acesso por índice exige uma lista.")
            try:
                return lista[indice]
            except IndexError:
                raise ErroNox(f"Linha {linha}: índice fora dos limites da lista.")
        if tipo == "chamada":
            if no["alvo"]["tipo"] != "variavel":
                raise ErroNox(f"Linha {linha}: chamada inválida.")
            nome = no["alvo"]["nome"]
            argumentos = [self.avaliar(arg) for arg in no["argumentos"]]
            return self.chamar(nome, argumentos, linha)
        if tipo == "unario":
            valor = self.avaliar(no["valor"])
            if no["operador"] == "nao":
                return not self.booleano(valor, linha)
            if not isinstance(valor, (int, float)) or isinstance(valor, bool):
                raise ErroNox(f"Linha {linha}: sinal exige um número.")
            return -valor if no["operador"] == "-" else valor
        if tipo == "binario":
            a = self.avaliar(no["esquerda"])
            op = no["operador"]
            if op == "e":
                return self.booleano(a, linha) and self.booleano(self.avaliar(no["direita"]), linha)
            if op == "ou":
                return self.booleano(a, linha) or self.booleano(self.avaliar(no["direita"]), linha)
            b = self.avaliar(no["direita"])
            try:
                if op == "+": return a + b
                if op == "-": return a - b
                if op == "*": return a * b
                if op == "/":
                    if b == 0: raise ErroNox(f"Linha {linha}: divisão por zero.")
                    return a / b
                if op == "%":
                    if b == 0: raise ErroNox(f"Linha {linha}: divisão por zero.")
                    return a % b
                if op == "==": return a == b
                if op == "!=": return a != b
                if op == "<": return a < b
                if op == ">": return a > b
                if op == "<=": return a <= b
                if op == ">=": return a >= b
            except TypeError:
                raise ErroNox(f"Linha {linha}: tipos incompatíveis na operação.")
        raise ErroNox("Erro interno ao avaliar expressão.")

    @staticmethod
    def indice(valor, linha: int) -> int:
        if not isinstance(valor, int) or isinstance(valor, bool):
            raise ErroNox(f"Linha {linha}: o índice precisa ser um número inteiro.")
        return valor

    @staticmethod
    def booleano(valor, linha: int) -> bool:
        if not isinstance(valor, bool):
            raise ErroNox(f"Linha {linha}: a condição precisa ser verdadeiro ou falso.")
        return valor

    def chamar(self, nome: str, argumentos: list, linha: int):
        if nome == "tamanho":
            if len(argumentos) != 1 or not isinstance(argumentos[0], (list, str)):
                raise ErroNox(f"Linha {linha}: tamanho() recebe uma lista ou texto.")
            return len(argumentos[0])
        if nome == "adicionar":
            if len(argumentos) != 2 or not isinstance(argumentos[0], list):
                raise ErroNox(f"Linha {linha}: adicionar() recebe uma lista e um valor.")
            argumentos[0].append(argumentos[1])
            return None
        if nome == "ler":
            if len(argumentos) > 1:
                raise ErroNox(f"Linha {linha}: ler() recebe zero ou um argumento.")
            mensagem = argumentos[0] if argumentos else ""
            if not isinstance(mensagem, str):
                raise ErroNox(f"Linha {linha}: a mensagem de ler() precisa ser um texto.")
            try:
                return self.entrada(mensagem)
            except (EOFError, OSError) as erro:
                raise ErroNox(f"Linha {linha}: não foi possível ler a entrada ({erro}).")
        if nome not in self.funcoes:
            raise ErroNox(f"Linha {linha}: função '{nome}' não foi definida.")
        funcao = self.funcoes[nome]
        parametros = funcao["parametros"]
        if len(argumentos) != len(parametros):
            raise ErroNox(f"Linha {linha}: '{nome}' espera {len(parametros)} argumento(s), recebeu {len(argumentos)}.")
        if self.profundidade >= self.limite_chamadas:
            raise ErroNox(f"Linha {linha}: limite de chamadas de função atingido.")
        anteriores = self.variaveis
        nomes_anteriores = self.nomes_locais
        locais = dict(zip(parametros, argumentos))
        self.variaveis = {**anteriores, **locais}
        self.nomes_locais = set(parametros)
        self.profundidade += 1
        try:
            try:
                self.executar_comandos(funcao["corpo"])
            except RetornoNox as retorno:
                return retorno.args[0] if retorno.args else None
            return None
        finally:
            self.variaveis = anteriores
            self.nomes_locais = nomes_anteriores
            self.profundidade -= 1

    def executar_comandos(self, comandos: list[dict]) -> None:
        for comando in comandos:
            tipo = comando["tipo"]
            linha = comando["linha"]
            if tipo == "importar":
                if self.arquivo_atual is None:
                    raise ErroNox(f"Linha {linha}: importar só funciona ao executar um arquivo Nox.")
                caminho = (self.arquivo_atual.parent / comando["caminho"]).resolve()
                if caminho in self.modulos_carregados:
                    continue
                if caminho in self.modulos_carregando:
                    raise ErroNox(f"Linha {linha}: dependência circular detectada ao importar '{comando['caminho']}'.")
                if caminho.suffix != ".nox":
                    raise ErroNox(f"Linha {linha}: módulos Nox devem usar a extensão .nox.")
                try:
                    codigo_modulo = caminho.read_text(encoding="utf-8")
                except OSError as erro:
                    raise ErroNox(f"Linha {linha}: não foi possível importar '{comando['caminho']}': {erro}.")
                self.modulos_carregando.add(caminho)
                arquivo_anterior = self.arquivo_atual
                self.arquivo_atual = caminho
                try:
                    comandos_modulo = Analisador(analisar_tokens(codigo_modulo)).programa()
                    self.executar_comandos(comandos_modulo)
                    self.modulos_carregados.add(caminho)
                finally:
                    self.arquivo_atual = arquivo_anterior
                    self.modulos_carregando.remove(caminho)
            elif tipo == "mostrar":
                print(self.avaliar(comando["valor"]))
            elif tipo == "declarar":
                nome = comando["nome"]
                if nome in self.nomes_locais or (self.profundidade == 0 and nome in self.variaveis):
                    raise ErroNox(f"Linha {linha}: variável '{nome}' já foi declarada.")
                self.variaveis[nome] = self.avaliar(comando["valor"])
                if self.profundidade > 0:
                    self.nomes_locais.add(nome)
            elif tipo == "atribuir":
                nome = comando["nome"]
                if nome not in self.variaveis:
                    raise ErroNox(f"Linha {linha}: variável '{nome}' não foi definida.")
                valor = self.avaliar(comando["valor"])
                if self.profundidade > 0 and nome not in self.nomes_locais:
                    self.globais[nome] = valor
                self.variaveis[nome] = valor
            elif tipo == "atribuir_indice":
                nome = comando["nome"]
                if nome not in self.variaveis or not isinstance(self.variaveis[nome], list):
                    raise ErroNox(f"Linha {linha}: '{nome}' não é uma lista definida.")
                indice = self.indice(self.avaliar(comando["indice"]), linha)
                try:
                    self.variaveis[nome][indice] = self.avaliar(comando["valor"])
                except IndexError:
                    raise ErroNox(f"Linha {linha}: índice fora dos limites da lista.")
            elif tipo == "funcao":
                nome = comando["nome"]
                if nome in self.funcoes or nome in ("mostrar", "ler", "tamanho", "adicionar"):
                    raise ErroNox(f"Linha {linha}: função '{nome}' já existe ou é reservada.")
                self.funcoes[nome] = comando
            elif tipo == "expressao":
                self.avaliar(comando["valor"])
            elif tipo == "retornar":
                if self.profundidade == 0:
                    raise ErroNox(f"Linha {linha}: retornar só pode ser usado dentro de uma função.")
                raise RetornoNox(self.avaliar(comando["valor"]) if comando["valor"] else None)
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


def executar(codigo: str, entrada: Callable[[str], str] | None = None,
             arquivo_atual: str | Path | None = None) -> None:
    tokens = analisar_tokens(codigo)
    comandos = Analisador(tokens).programa()
    interpretador = Interpretador(entrada=entrada)
    if arquivo_atual is not None:
        interpretador.arquivo_atual = Path(arquivo_atual).resolve()
    interpretador.executar_comandos(comandos)


def verificar_sintaxe(codigo: str) -> None:
    """Analisa um programa sem executar suas instruções."""
    Analisador(analisar_tokens(codigo)).programa()


def main() -> int:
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
