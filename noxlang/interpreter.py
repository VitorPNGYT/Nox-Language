"""Motor de execução da linguagem Nox."""
from __future__ import annotations
from pathlib import Path
from typing import Callable
from dataclasses import dataclass
from .errors import ErroNox, RetornoNox, InterromperNox, ContinuarNox
from .lexer import analisar_tokens
from .parser import Analisador


@dataclass(slots=True, eq=False)
class ClasseNox:
    nome: str
    metodos: dict[str, dict]


@dataclass(slots=True, eq=False)
class InstanciaNox:
    classe: ClasseNox
    atributos: dict[str, object]


@dataclass(slots=True, eq=False)
class MetodoVinculadoNox:
    instancia: InstanciaNox
    nome: str
    definicao: dict


class Interpretador:
    def __init__(self, limite_repeticoes: int = 10000, limite_chamadas: int = 100,
                 entrada: Callable[[str], str] | None = None,
                 observador: Callable[[dict, "Interpretador"], None] | None = None):
        if not isinstance(limite_repeticoes, int) or isinstance(limite_repeticoes, bool) or limite_repeticoes < 1:
            raise ValueError("limite_repeticoes precisa ser um inteiro positivo.")
        if not isinstance(limite_chamadas, int) or isinstance(limite_chamadas, bool) or limite_chamadas < 1:
            raise ValueError("limite_chamadas precisa ser um inteiro positivo.")
        self.variaveis: dict[str, object] = {}
        self.globais = self.variaveis
        self.funcoes: dict[str, dict] = {}
        self.classes: dict[str, ClasseNox] = {}
        self.limite_repeticoes = limite_repeticoes
        self.entrada = entrada if entrada is not None else input
        self.observador = observador
        self.profundidade = 0
        self.nomes_locais: set[str] = set()
        self.limite_chamadas = limite_chamadas
        self.nivel_laco = 0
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
        if tipo == "dicionario":
            resultado = {}
            for chave, expressao in no["itens"]:
                if chave in resultado:
                    raise ErroNox(f"Linha {linha}: chave duplicada no dicionário: '{chave}'.")
                resultado[chave] = self.avaliar(expressao)
            return resultado
        if tipo == "variavel":
            nome = no["nome"]
            if nome not in self.variaveis:
                raise ErroNox(f"Linha {linha}: variável '{nome}' não foi definida.")
            return self.variaveis[nome]
        if tipo == "indice":
            lista = self.avaliar(no["lista"])
            indice = self.avaliar(no["indice"])
            if isinstance(lista, list):
                indice = self.indice(indice, linha)
                try:
                    return lista[indice]
                except IndexError:
                    raise ErroNox(f"Linha {linha}: índice fora dos limites da lista.")
            if isinstance(lista, dict):
                if not isinstance(indice, str):
                    raise ErroNox(f"Linha {linha}: a chave do dicionário precisa ser um texto.")
                if indice not in lista:
                    raise ErroNox(f"Linha {linha}: chave '{indice}' não encontrada no dicionário.")
                return lista[indice]
            raise ErroNox(f"Linha {linha}: o acesso por índice exige uma lista ou dicionário.")
        if tipo == "atributo":
            alvo = self.avaliar(no["alvo"])
            if not isinstance(alvo, InstanciaNox):
                raise ErroNox(f"Linha {linha}: atributos só podem ser acessados em objetos.")
            nome = no["nome"]
            if nome in alvo.atributos:
                return alvo.atributos[nome]
            if nome in alvo.classe.metodos:
                return MetodoVinculadoNox(alvo, nome, alvo.classe.metodos[nome])
            raise ErroNox(f"Linha {linha}: atributo ou método '{nome}' não existe na classe '{alvo.classe.nome}'.")
        if tipo == "chamada":
            argumentos = [self.avaliar(arg) for arg in no["argumentos"]]
            if no["alvo"]["tipo"] == "variavel":
                return self.chamar(no["alvo"]["nome"], argumentos, linha)
            alvo = self.avaliar(no["alvo"])
            if isinstance(alvo, MetodoVinculadoNox):
                return self.executar_funcao(
                    f"{alvo.instancia.classe.nome}.{alvo.nome}",
                    alvo.definicao, [alvo.instancia, *argumentos], linha
                )
            raise ErroNox(f"Linha {linha}: o valor informado não pode ser chamado.")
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
            if len(argumentos) != 1 or not isinstance(argumentos[0], (list, dict, str)):
                raise ErroNox(f"Linha {linha}: tamanho() recebe uma lista, dicionário ou texto.")
            return len(argumentos[0])
        if nome == "tipo":
            if len(argumentos) != 1:
                raise ErroNox(f"Linha {linha}: tipo() recebe um argumento.")
            valor = argumentos[0]
            if valor is None: return "nulo"
            if isinstance(valor, bool): return "booleano"
            if isinstance(valor, int): return "numero_inteiro"
            if isinstance(valor, float): return "numero_decimal"
            if isinstance(valor, str): return "texto"
            if isinstance(valor, list): return "lista"
            if isinstance(valor, dict): return "dicionario"
            if isinstance(valor, InstanciaNox): return "objeto"
            if isinstance(valor, ClasseNox): return "classe"
            return "desconhecido"
        if nome == "texto":
            if len(argumentos) != 1:
                raise ErroNox(f"Linha {linha}: texto() recebe um argumento.")
            valor = argumentos[0]
            if valor is True: return "verdadeiro"
            if valor is False: return "falso"
            if valor is None: return "nulo"
            if isinstance(valor, InstanciaNox): return f"<objeto {valor.classe.nome}>"
            if isinstance(valor, ClasseNox): return f"<classe {valor.nome}>"
            return str(valor)
        if nome == "numero":
            if len(argumentos) != 1 or isinstance(argumentos[0], bool):
                raise ErroNox(f"Linha {linha}: numero() recebe um número ou texto numérico.")
            valor = argumentos[0]
            if isinstance(valor, (int, float)): return valor
            if isinstance(valor, str):
                try:
                    return float(valor) if any(ch in valor.lower() for ch in (".", "e")) else int(valor)
                except ValueError:
                    raise ErroNox(f"Linha {linha}: não foi possível converter '{valor}' em número.")
            raise ErroNox(f"Linha {linha}: tipo incompatível para numero().")
        if nome == "absoluto":
            if len(argumentos) != 1 or not isinstance(argumentos[0], (int, float)) or isinstance(argumentos[0], bool):
                raise ErroNox(f"Linha {linha}: absoluto() recebe um número.")
            return abs(argumentos[0])
        if nome == "arredondar":
            if len(argumentos) not in (1, 2) or not isinstance(argumentos[0], (int, float)) or isinstance(argumentos[0], bool):
                raise ErroNox(f"Linha {linha}: arredondar() recebe um número e casas decimais opcionais.")
            casas = argumentos[1] if len(argumentos) == 2 else 0
            if not isinstance(casas, int) or isinstance(casas, bool):
                raise ErroNox(f"Linha {linha}: casas decimais precisa ser um inteiro.")
            return round(argumentos[0], casas)
        if nome in ("minimo", "maximo"):
            if len(argumentos) < 2 or any(not isinstance(v, (int, float)) or isinstance(v, bool) for v in argumentos):
                raise ErroNox(f"Linha {linha}: {nome}() recebe pelo menos dois números.")
            return min(argumentos) if nome == "minimo" else max(argumentos)
        if nome == "inserir":
            if len(argumentos) != 3 or not isinstance(argumentos[0], list):
                raise ErroNox(f"Linha {linha}: inserir() recebe lista, índice e valor.")
            indice = self.indice(argumentos[1], linha)
            if indice < -len(argumentos[0]) or indice > len(argumentos[0]):
                raise ErroNox(f"Linha {linha}: índice fora dos limites para inserir().")
            argumentos[0].insert(indice, argumentos[2])
            return None
        if nome == "remover":
            if len(argumentos) != 2:
                raise ErroNox(f"Linha {linha}: remover() recebe uma lista e índice ou dicionário e chave.")
            recipiente, chave = argumentos
            try:
                if isinstance(recipiente, list):
                    return recipiente.pop(self.indice(chave, linha))
                if isinstance(recipiente, dict) and isinstance(chave, str):
                    if chave not in recipiente:
                        raise ErroNox(f"Linha {linha}: chave '{chave}' não encontrada.")
                    return recipiente.pop(chave)
            except IndexError:
                raise ErroNox(f"Linha {linha}: índice fora dos limites da lista.")
            raise ErroNox(f"Linha {linha}: combinação inválida para remover().")
        if nome == "chaves":
            if len(argumentos) != 1 or not isinstance(argumentos[0], dict):
                raise ErroNox(f"Linha {linha}: chaves() recebe um dicionário.")
            return list(argumentos[0].keys())
        if nome == "valores":
            if len(argumentos) != 1 or not isinstance(argumentos[0], dict):
                raise ErroNox(f"Linha {linha}: valores() recebe um dicionário.")
            return list(argumentos[0].values())
        if nome == "contem":
            if len(argumentos) != 2:
                raise ErroNox(f"Linha {linha}: contem() recebe dois argumentos.")
            try:
                return argumentos[1] in argumentos[0]
            except TypeError:
                raise ErroNox(f"Linha {linha}: tipo incompatível em contem().")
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
        if nome in self.classes:
            classe = self.classes[nome]
            instancia = InstanciaNox(classe, {})
            iniciar = classe.metodos.get("iniciar")
            if iniciar is None:
                if argumentos:
                    raise ErroNox(f"Linha {linha}: '{nome}' não possui iniciar() e não recebe argumentos.")
            else:
                self.executar_funcao(f"{nome}.iniciar", iniciar, [instancia, *argumentos], linha)
            return instancia
        if nome not in self.funcoes:
            raise ErroNox(f"Linha {linha}: função '{nome}' não foi definida.")
        return self.executar_funcao(nome, self.funcoes[nome], argumentos, linha)

    def executar_funcao(self, nome: str, funcao: dict, argumentos: list, linha: int):
        parametros = funcao["parametros"]
        if len(argumentos) != len(parametros):
            raise ErroNox(f"Linha {linha}: '{nome}' espera {len(parametros)} argumento(s), recebeu {len(argumentos)}.")
        if self.profundidade >= self.limite_chamadas:
            raise ErroNox(f"Linha {linha}: limite de chamadas de função atingido.")
        anteriores = self.variaveis
        nomes_anteriores = self.nomes_locais
        lacos_anteriores = self.nivel_laco
        locais = dict(zip(parametros, argumentos))
        self.variaveis = {**anteriores, **locais}
        self.nomes_locais = set(parametros)
        self.nivel_laco = 0
        self.profundidade += 1
        try:
            try:
                self.executar_comandos(funcao["corpo"])
            except RetornoNox as retorno:
                return retorno.args[0] if retorno.args else None
            except ErroNox as erro:
                erro.adicionar_contexto(nome, linha)
                raise
            return None
        finally:
            self.variaveis = anteriores
            self.nomes_locais = nomes_anteriores
            self.nivel_laco = lacos_anteriores
            self.profundidade -= 1

    def executar_comandos(self, comandos: list[dict]) -> None:
        for comando in comandos:
            if self.observador is not None:
                self.observador(comando, self)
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
                if nome not in self.variaveis or not isinstance(self.variaveis[nome], (list, dict)):
                    raise ErroNox(f"Linha {linha}: '{nome}' não é uma lista ou dicionário definido.")
                indice = self.avaliar(comando["indice"])
                valor = self.avaliar(comando["valor"])
                if isinstance(self.variaveis[nome], list):
                    indice = self.indice(indice, linha)
                    try:
                        self.variaveis[nome][indice] = valor
                    except IndexError:
                        raise ErroNox(f"Linha {linha}: índice fora dos limites da lista.")
                else:
                    if not isinstance(indice, str):
                        raise ErroNox(f"Linha {linha}: a chave do dicionário precisa ser um texto.")
                    self.variaveis[nome][indice] = valor
            elif tipo == "atribuir_atributo":
                instancia = self.avaliar(comando["alvo"]["alvo"])
                if not isinstance(instancia, InstanciaNox):
                    raise ErroNox(f"Linha {linha}: só é possível alterar atributos de objetos.")
                nome_atributo = comando["alvo"]["nome"]
                if nome_atributo in instancia.classe.metodos:
                    raise ErroNox(f"Linha {linha}: '{nome_atributo}' é um método e não pode ser substituído.")
                instancia.atributos[nome_atributo] = self.avaliar(comando["valor"])
            elif tipo == "funcao":
                nome = comando["nome"]
                if nome in self.funcoes or nome in self.classes or nome in ("mostrar", "ler", "tamanho", "adicionar", "chaves", "valores", "contem", "tipo", "texto", "numero", "absoluto", "arredondar", "minimo", "maximo", "inserir", "remover"):
                    raise ErroNox(f"Linha {linha}: função '{nome}' já existe ou é reservada.")
                self.funcoes[nome] = comando
            elif tipo == "classe":
                if self.profundidade > 0:
                    raise ErroNox(f"Linha {linha}: classes só podem ser declaradas no escopo global.")
                nome = comando["nome"]
                if nome in self.classes or nome in self.funcoes or nome in (
                    "mostrar", "ler", "tamanho", "adicionar", "chaves", "valores",
                    "contem", "tipo", "texto", "numero", "absoluto", "arredondar",
                    "minimo", "maximo", "inserir", "remover"
                ):
                    raise ErroNox(f"Linha {linha}: classe '{nome}' já existe ou é reservada.")
                metodos = {}
                for declaracao in comando["corpo"]:
                    if declaracao["tipo"] != "funcao":
                        raise ErroNox(f"Linha {declaracao['linha']}: uma classe só pode conter métodos declarados com funcao.")
                    nome_metodo = declaracao["nome"]
                    if nome_metodo in metodos:
                        raise ErroNox(f"Linha {declaracao['linha']}: método '{nome_metodo}' já foi declarado.")
                    if not declaracao["parametros"] or declaracao["parametros"][0] != "self":
                        raise ErroNox(f"Linha {declaracao['linha']}: o primeiro parâmetro de todo método precisa ser self.")
                    metodos[nome_metodo] = declaracao
                self.classes[nome] = ClasseNox(nome, metodos)
            elif tipo == "expressao":
                self.avaliar(comando["valor"])
            elif tipo == "retornar":
                if self.profundidade == 0:
                    raise ErroNox(f"Linha {linha}: retornar só pode ser usado dentro de uma função.")
                raise RetornoNox(self.avaliar(comando["valor"]) if comando["valor"] else None)
            elif tipo == "se":
                condicao = self.booleano(self.avaliar(comando["condicao"]), linha)
                self.executar_comandos(comando["entao"] if condicao else comando["senao"])
            elif tipo == "para":
                colecao = self.avaliar(comando["colecao"])
                if isinstance(colecao, dict):
                    itens = list(colecao.keys())
                elif isinstance(colecao, (list, str)):
                    itens = colecao
                else:
                    raise ErroNox(f"Linha {linha}: para exige uma lista, texto ou dicionário.")
                nome = comando["nome"]
                if self.profundidade > 0:
                    self.nomes_locais.add(nome)
                self.nivel_laco += 1
                try:
                    for indice, item in enumerate(itens):
                        if indice >= self.limite_repeticoes:
                            raise ErroNox(f"Linha {linha}: limite de repetições atingido.")
                        self.variaveis[nome] = item
                        try:
                            self.executar_comandos(comando["corpo"])
                        except ContinuarNox:
                            continue
                        except InterromperNox:
                            break
                finally:
                    self.nivel_laco -= 1
            elif tipo == "interromper":
                if self.nivel_laco == 0:
                    raise ErroNox(f"Linha {linha}: interromper só pode ser usado dentro de um laço.")
                raise InterromperNox()
            elif tipo == "continuar":
                if self.nivel_laco == 0:
                    raise ErroNox(f"Linha {linha}: continuar só pode ser usado dentro de um laço.")
                raise ContinuarNox()
            elif tipo == "enquanto":
                ciclos = 0
                self.nivel_laco += 1
                try:
                    while self.booleano(self.avaliar(comando["condicao"]), linha):
                        ciclos += 1
                        if ciclos > self.limite_repeticoes:
                            raise ErroNox(f"Linha {linha}: limite de repetições atingido.")
                        try:
                            self.executar_comandos(comando["corpo"])
                        except ContinuarNox:
                            continue
                        except InterromperNox:
                            break
                finally:
                    self.nivel_laco -= 1


