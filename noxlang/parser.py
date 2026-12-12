"""Analisador sintático e construção da árvore de instruções Nox."""
from __future__ import annotations
from .errors import ErroNox
from .lexer import Token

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

        if token.tipo == "IDENT" and token.valor == "classe":
            self.avancar()
            nome = self.exigir_identificador("esperado nome da classe.")
            self.fim_da_linha()
            corpo = self.programa(("fim",))
            self.exigir("fim", "esperado 'fim' para encerrar a classe.")
            self.fim_da_linha()
            return {"tipo": "classe", "nome": nome.valor, "corpo": corpo, "linha": token.linha}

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

        if token.tipo == "IDENT" and token.valor == "para":
            self.avancar()
            nome = self.exigir_identificador("esperado nome da variável do laço.")
            self.exigir("em", "esperado 'em' depois da variável do laço.")
            colecao = self.expressao()
            self.fim_da_linha()
            corpo = self.programa(("fim",))
            self.exigir("fim", "esperado 'fim' para encerrar o para.")
            self.fim_da_linha()
            return {"tipo": "para", "nome": nome.valor, "colecao": colecao,
                    "corpo": corpo, "linha": token.linha}

        if token.tipo == "IDENT" and token.valor in ("interromper", "continuar"):
            self.avancar()
            self.fim_da_linha()
            return {"tipo": token.valor, "linha": token.linha}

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
            if self.atual.valor == ".":
                self.pos -= 1
                alvo = self.expressao()
                if self.aceitar("="):
                    if alvo["tipo"] != "atributo":
                        raise ErroNox(f"Linha {nome.linha}: destino de atribuição inválido.")
                    valor = self.expressao()
                    self.fim_da_linha()
                    return {"tipo": "atribuir_atributo", "alvo": alvo, "valor": valor, "linha": nome.linha}
                if alvo["tipo"] == "chamada":
                    self.fim_da_linha()
                    return {"tipo": "expressao", "valor": alvo, "linha": nome.linha}
                raise ErroNox(f"Linha {nome.linha}: expressão não pode ser usada como instrução.")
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
        elif token.valor == "{":
            itens = []
            if self.atual.valor != "}":
                while True:
                    chave = self.avancar()
                    if chave.tipo != "TEXTO":
                        raise ErroNox(f"Linha {chave.linha}: chaves de dicionário precisam ser textos.")
                    self.exigir(":", "esperado ':' depois da chave do dicionário.")
                    valor = self.expressao()
                    itens.append((chave.valor, valor))
                    if not self.aceitar(","):
                        break
            self.exigir("}", "esperado '}' depois dos itens do dicionário.")
            esquerda = {"tipo": "dicionario", "itens": itens, "linha": token.linha}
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
            if self.atual.valor == ".":
                if 7 < minimo:
                    break
                self.avancar()
                atributo = self.exigir_identificador("esperado nome do atributo depois de '.'.")
                esquerda = {"tipo": "atributo", "alvo": esquerda, "nome": atributo.valor,
                            "linha": atributo.linha}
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


