import unittest
import tempfile
from pathlib import Path
from nox import ErroNox, executar, verificar_sintaxe


class TestesNox(unittest.TestCase):
    def rodar(self, codigo, entrada=None):
        import contextlib
        import io
        saida = io.StringIO()
        with contextlib.redirect_stdout(saida):
            executar(codigo, entrada=entrada)
        return saida.getvalue().strip().splitlines()

    def test_mostrar_texto_e_conta(self):
        self.assertEqual(self.rodar('mostrar("Oi")\nmostrar(2 + 3 * 4)'), ["Oi", "14"])

    def test_variavel_e_atribuicao(self):
        self.assertEqual(self.rodar('variavel x = 2\nx = x + 5\nmostrar(x)'), ["7"])

    def test_condicao(self):
        codigo = 'variavel x = 4\nse x > 2\n mostrar("sim")\nsenao\n mostrar("nao")\nfim'
        self.assertEqual(self.rodar(codigo), ["sim"])

    def test_enquanto(self):
        codigo = 'variavel x = 1\nenquanto x <= 3\n mostrar(x)\n x = x + 1\nfim'
        self.assertEqual(self.rodar(codigo), ["1", "2", "3"])

    def test_variavel_inexistente(self):
        with self.assertRaisesRegex(ErroNox, "não foi definida"):
            self.rodar("mostrar(x)")

    def test_divisao_por_zero(self):
        with self.assertRaisesRegex(ErroNox, "divisão por zero"):
            self.rodar("mostrar(5 / 0)")

    def test_funcao_com_parametros_e_retorno(self):
        codigo = """funcao somar(a, b)
    retornar a + b
fim
mostrar(somar(4, 6))"""
        self.assertEqual(self.rodar(codigo), ["10"])

    def test_funcao_sem_retorno(self):
        codigo = """funcao saudacao(nome)
    mostrar("Olá " + nome)
fim
saudacao("Nox")"""
        self.assertEqual(self.rodar(codigo), ["Olá Nox"])

    def test_funcao_com_escopo_local(self):
        codigo = """variavel valor = 10
funcao teste()
    variavel valor = 99
    mostrar(valor)
fim
teste()
mostrar(valor)"""
        self.assertEqual(self.rodar(codigo), ["99", "10"])

    def test_lista_e_indice(self):
        codigo = """variavel numeros = [10, 20, 30]
mostrar(numeros[1])
numeros[1] = 42
mostrar(numeros[1])"""
        self.assertEqual(self.rodar(codigo), ["20", "42"])

    def test_tamanho_e_adicionar(self):
        codigo = """variavel itens = [1, 2]
adicionar(itens, 3)
mostrar(tamanho(itens))"""
        self.assertEqual(self.rodar(codigo), ["3"])

    def test_entrada_ler(self):
        codigo = 'variavel nome = ler("Nome: ")\nmostrar("Olá " + nome)'
        self.assertEqual(self.rodar(codigo, entrada=lambda mensagem: "Nox"), ["Olá Nox"])

    def test_indice_fora_dos_limites(self):
        with self.assertRaisesRegex(ErroNox, "índice fora"):
            self.rodar("variavel lista = [1]\nmostrar(lista[3])")


    def test_importar_modulo_relativo(self):
        with tempfile.TemporaryDirectory() as pasta:
            raiz = Path(pasta)
            (raiz / "matematica.nox").write_text(
                "funcao dobro(n)\n retornar n * 2\nfim\n", encoding="utf-8"
            )
            principal = raiz / "principal.nox"
            codigo = 'importar "matematica.nox"\nmostrar(dobro(9))'
            import contextlib
            import io
            saida = io.StringIO()
            with contextlib.redirect_stdout(saida):
                executar(codigo, arquivo_atual=principal)
            self.assertEqual(saida.getvalue().strip(), "18")

    def test_importacao_repetida_nao_reexecuta_modulo(self):
        with tempfile.TemporaryDirectory() as pasta:
            raiz = Path(pasta)
            modulo = raiz / "dados.nox"
            modulo.write_text('mostrar("carregado")\n', encoding="utf-8")
            principal = raiz / "principal.nox"
            codigo = 'importar "dados.nox"\nimportar "dados.nox"'
            import contextlib
            import io
            saida = io.StringIO()
            with contextlib.redirect_stdout(saida):
                executar(codigo, arquivo_atual=principal)
            self.assertEqual(saida.getvalue().strip().splitlines(), ["carregado"])


    def test_verificacao_de_sintaxe_nao_executa(self):
        verificar_sintaxe('mostrar("não deve aparecer")')
        with self.assertRaises(ErroNox):
            verificar_sintaxe("mostrar(1 + )")


    def test_dicionario_criar_ler_e_alterar(self):
        codigo = """variavel pessoa = {"nome": "Nox", "nivel": 1}
mostrar(pessoa["nome"])
pessoa["nivel"] = 2
mostrar(pessoa["nivel"])
mostrar(tamanho(pessoa))"""
        self.assertEqual(self.rodar(codigo), ["Nox", "2", "2"])

    def test_funcoes_internas_de_dicionario(self):
        codigo = """variavel dados = {"a": 10, "b": 20}
mostrar(tamanho(chaves(dados)))
mostrar(contem(dados, "a"))"""
        self.assertEqual(self.rodar(codigo), ["2", "True"])

    def test_chave_inexistente(self):
        with self.assertRaisesRegex(ErroNox, "chave 'x' não encontrada"):
            self.rodar('variavel dados = {"a": 1}\nmostrar(dados["x"])')


    def test_biblioteca_padrao_conversoes_e_numeros(self):
        codigo = """mostrar(tipo(12))
mostrar(texto(verdadeiro))
mostrar(numero("42"))
mostrar(absoluto(-8))
mostrar(arredondar(3.14159, 2))
mostrar(minimo(8, 3, 5))
mostrar(maximo(8, 3, 5))"""
        self.assertEqual(self.rodar(codigo), [
            "numero_inteiro", "verdadeiro", "42", "8", "3.14", "3", "8"
        ])

    def test_biblioteca_padrao_listas(self):
        codigo = """variavel itens = [1, 3]
inserir(itens, 1, 2)
mostrar(remover(itens, 0))
mostrar(itens[0])"""
        self.assertEqual(self.rodar(codigo), ["1", "2"])


    def test_funcao_pode_atualizar_variavel_global(self):
        codigo = """variavel total = 5
funcao incrementar()
    total = total + 1
fim
incrementar()
mostrar(total)"""
        self.assertEqual(self.rodar(codigo), ["6"])

    def test_importacao_circular_e_detectada(self):
        with tempfile.TemporaryDirectory() as pasta:
            raiz = Path(pasta)
            (raiz / "a.nox").write_text('importar "b.nox"\n', encoding="utf-8")
            (raiz / "b.nox").write_text('importar "a.nox"\n', encoding="utf-8")
            principal = raiz / "principal.nox"
            codigo = 'importar "a.nox"'
            with self.assertRaisesRegex(ErroNox, "circular"):
                executar(codigo, arquivo_atual=principal)


    def test_para_em_lista(self):
        codigo = """variavel valores = [2, 4, 6]
para item em valores
    mostrar(item)
fim"""
        self.assertEqual(self.rodar(codigo), ["2", "4", "6"])

    def test_interromper_e_continuar(self):
        codigo = """variavel valores = [1, 2, 3, 4, 5]
para item em valores
    se item == 2
        continuar
    fim
    se item == 4
        interromper
    fim
    mostrar(item)
fim"""
        self.assertEqual(self.rodar(codigo), ["1", "3"])

    def test_interromper_fora_de_laco(self):
        with self.assertRaisesRegex(ErroNox, "dentro de um laço"):
            self.rodar("interromper")


    def test_observador_de_execucao_recebe_instrucoes(self):
        instrucoes = []
        executar(
            'variavel x = 1\nmostrar(x)',
            observador=lambda comando, interpretador: instrucoes.append(comando["tipo"])
        )
        self.assertEqual(instrucoes, ["declarar", "mostrar"])


    def test_rastreamento_de_chamadas_em_erro(self):
        codigo = """funcao dividir()
    retornar 10 / 0
fim
funcao executar()
    retornar dividir()
fim
executar()"""
        with self.assertRaises(ErroNox) as contexto:
            self.rodar(codigo)
        mensagem = str(contexto.exception)
        self.assertIn("Rastreamento de chamadas", mensagem)
        self.assertIn("dividir", mensagem)
        self.assertIn("executar", mensagem)


    def test_condicao_exige_booleano(self):
        with self.assertRaisesRegex(ErroNox, "condição precisa"):
            self.rodar("se 1\n mostrar(1)\nfim")

    def test_indice_de_lista_exige_inteiro(self):
        with self.assertRaisesRegex(ErroNox, "índice precisa ser"):
            self.rodar("variavel itens = [1]\nmostrar(itens[0.5])")

    def test_retorno_fora_de_funcao(self):
        with self.assertRaisesRegex(ErroNox, "dentro de uma função"):
            self.rodar("retornar 10")

    def test_continuar_fora_de_laco(self):
        with self.assertRaisesRegex(ErroNox, "dentro de um laço"):
            self.rodar("continuar")

    def test_limite_de_recursao(self):
        codigo = """funcao repetir()
    retornar repetir()
fim
repetir()"""
        with self.assertRaisesRegex(ErroNox, "limite de chamadas"):
            self.rodar(codigo)

    def test_limite_de_enquanto(self):
        codigo = "variavel temporaria = 1\nenquanto verdadeiro\n temporaria = temporaria + 1\nfim"
        with self.assertRaisesRegex(ErroNox, "limite de repetições"):
            self.rodar(codigo)

    def test_dicionario_rejeita_chave_repetida(self):
        with self.assertRaisesRegex(ErroNox, "chave duplicada"):
            self.rodar('variavel dados = {"a": 1, "a": 2}')

    def test_dicionario_exige_chaves_texto(self):
        with self.assertRaisesRegex(ErroNox, "chaves de dicionário precisam ser textos"):
            self.rodar("variavel dados = {1: \"um\"}")

    def test_importacao_de_arquivo_inexistente(self):
        with tempfile.TemporaryDirectory() as pasta:
            principal = Path(pasta) / "principal.nox"
            with self.assertRaisesRegex(ErroNox, "não foi possível importar"):
                executar('importar "ausente.nox"', arquivo_atual=principal)


    def test_classe_cria_objeto_e_guarda_atributos(self):
        codigo = """classe Jogador
    funcao iniciar(self, nome, vida)
        self.nome = nome
        self.vida = vida
    fim
fim
variavel sonic = Jogador("Sonic", 100)
mostrar(sonic.nome)
mostrar(sonic.vida)
sonic.vida = 80
mostrar(sonic.vida)
mostrar(tipo(sonic))"""
        self.assertEqual(self.rodar(codigo), ["Sonic", "100", "80", "objeto"])

    def test_metodos_acessam_e_alteram_o_proprio_objeto(self):
        codigo = """classe Contador
    funcao iniciar(self)
        self.valor = 0
    fim
    funcao somar(self, quantidade)
        self.valor = self.valor + quantidade
        retornar self.valor
    fim
fim
variavel contador = Contador()
mostrar(contador.somar(3))
mostrar(contador.somar(4))
mostrar(contador.valor)"""
        self.assertEqual(self.rodar(codigo), ["3", "7", "7"])

    def test_objetos_da_mesma_classe_tem_atributos_independentes(self):
        codigo = """classe Caixa
    funcao iniciar(self, valor)
        self.valor = valor
    fim
fim
variavel primeira = Caixa(10)
variavel segunda = Caixa(20)
primeira.valor = 15
mostrar(primeira.valor)
mostrar(segunda.valor)"""
        self.assertEqual(self.rodar(codigo), ["15", "20"])

    def test_classe_sem_construtor_nao_recebe_argumentos(self):
        codigo = """classe Vazia
fim
variavel objeto = Vazia()"""
        self.rodar(codigo)
        with self.assertRaisesRegex(ErroNox, "não possui iniciar"):
            self.rodar('classe Vazia\nfim\nvariavel objeto = Vazia(1)')

    def test_metodo_precisa_de_self(self):
        codigo = """classe Invalida
    funcao iniciar(nome)
        mostrar(nome)
    fim
fim
variavel objeto = Invalida()"""
        with self.assertRaisesRegex(ErroNox, "primeiro parâmetro"):
            self.rodar(codigo)

    def test_acesso_a_atributo_inexistente(self):
        codigo = """classe Jogador
fim
variavel jogador = Jogador()
mostrar(jogador.nome)"""
        with self.assertRaisesRegex(ErroNox, "não existe"):
            self.rodar(codigo)

    def test_limites_de_execucao_configuraveis(self):
        codigo = "variavel contador = 0\nenquanto contador < 3\n contador = contador + 1\nfim"
        with self.assertRaisesRegex(ErroNox, "limite de repetições"):
            executar(codigo, limite_repeticoes=2)
        with self.assertRaises(ValueError):
            executar("mostrar(1)", limite_chamadas=0)


    def test_metodo_pode_chamar_outro_metodo(self):
        codigo = """classe Calculadora
    funcao iniciar(self, valor)
        self.valor = valor
    fim
    funcao dobrar(self)
        retornar self.multiplicar(2)
    fim
    funcao multiplicar(self, fator)
        retornar self.valor * fator
    fim
fim
variavel calculadora = Calculadora(12)
mostrar(calculadora.dobrar())"""
        self.assertEqual(self.rodar(codigo), ["24"])

    def test_nome_de_classe_e_funcao_nao_pode_colidir(self):
        codigo = """classe Coisa
fim
funcao Coisa()
    retornar 1
fim"""
        with self.assertRaisesRegex(ErroNox, "já existe ou é reservada"):
            self.rodar(codigo)

    def test_atributo_nao_pode_substituir_metodo(self):
        codigo = """classe Jogador
    funcao iniciar(self)
        self.vida = 10
    fim
    funcao curar(self)
        retornar self.vida
    fim
fim
variavel jogador = Jogador()
jogador.curar = 99"""
        with self.assertRaisesRegex(ErroNox, "é um método"):
            self.rodar(codigo)

    def test_construtor_valida_quantidade_de_argumentos(self):
        codigo = """classe Jogador
    funcao iniciar(self, nome)
        self.nome = nome
    fim
fim
variavel jogador = Jogador()"""
        with self.assertRaisesRegex(ErroNox, "espera 2 argumento"):
            self.rodar(codigo)


    def test_instancias_tem_identidade_independente(self):
        codigo = """classe Caixa
    funcao iniciar(self, valor)
        self.valor = valor
    fim
fim
variavel primeira = Caixa(5)
variavel segunda = Caixa(5)
mostrar(primeira == segunda)
mostrar(texto(primeira))"""
        self.assertEqual(self.rodar(codigo), ["False", "<objeto Caixa>"])


    def test_repl_aceita_definicao_de_classe_em_multiplas_linhas(self):
        from unittest.mock import patch
        from contextlib import redirect_stdout
        from io import StringIO
        from noxlang.repl import iniciar_repl
        comandos = [
            "classe Pessoa",
            "funcao iniciar(self, nome)",
            "self.nome = nome",
            "fim",
            "fim",
            'variavel pessoa = Pessoa("Nox")',
            "mostrar(pessoa.nome)",
            ":sair",
        ]
        saida = StringIO()
        with patch("builtins.input", side_effect=comandos), redirect_stdout(saida):
            iniciar_repl()
        self.assertIn("Nox", saida.getvalue())

    def test_quantidade_de_argumentos(self):
        codigo = "funcao dobro(x)\n retornar x * 2\nfim\nmostrar(dobro())"
        with self.assertRaisesRegex(ErroNox, "espera 1 argumento"):
            self.rodar(codigo)


if __name__ == "__main__":
    unittest.main()
