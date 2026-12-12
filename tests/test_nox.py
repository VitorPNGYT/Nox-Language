import unittest
from nox import ErroNox, executar


class TestesNox(unittest.TestCase):
    def rodar(self, codigo):
        import contextlib
        import io
        saida = io.StringIO()
        with contextlib.redirect_stdout(saida):
            executar(codigo)
        return saida.getvalue().strip().splitlines()

    def test_mostrar_texto_e_conta(self):
        self.assertEqual(self.rodar('mostrar("Oi")\nmostrar(2 + 3 * 4)'), ["Oi", "14"])

    def test_variavel_e_atribuicao(self):
        codigo = 'variavel x = 2\nx = x + 5\nmostrar(x)'
        self.assertEqual(self.rodar(codigo), ["7"])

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


if __name__ == "__main__":
    unittest.main()
