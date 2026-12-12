# Primeiros passos com Nox

Este guia acompanha a versão de desenvolvimento 0.3.0-dev.

## 1. Instalar

A Nox requer Python 3.10 ou superior.

```bash
python -m pip install .
nox --versao
```

Se estiver no Android, instale o Pydroid 3, abra o terminal integrado e execute o interpretador a partir da pasta do projeto. O aplicativo Nox Mobile ainda não existe.

## 2. Seu primeiro programa

Crie um arquivo chamado `ola.nox`:

```nox
mostrar("Olá, mundo!")
```

Execute:

```bash
nox ola.nox
```

## 3. Variáveis e contas

```nox
variavel nome = "Sonic"
variavel pontos = 10
pontos = pontos + 5
mostrar(nome)
mostrar(pontos)
```

Declare com `variavel` antes de usar. Depois, atribua novos valores usando o nome.

## 4. Decisões e repetições

```nox
variavel vidas = 3
se vidas > 0
    mostrar("O jogo continua")
senao
    mostrar("Fim de jogo")
fim

para numero_atual em [1, 2, 3]
    mostrar(numero_atual)
fim
```

Use `enquanto` para repetir enquanto uma condição for verdadeira. Dentro de laços, `interromper` encerra o laço e `continuar` pula para a próxima iteração.

## 5. Funções

```nox
funcao somar(a, b)
    retornar a + b
fim

mostrar(somar(8, 4))
```

Funções recebem parâmetros e podem devolver valores com `retornar`.

## 6. Listas e dicionários

```nox
variavel inventario = ["anel", "escudo"]
adicionar(inventario, "chave")
mostrar(inventario[2])

variavel jogador = {"nome": "Sonic", "vidas": 3}
mostrar(jogador["nome"])
jogador["vidas"] = 5
```

## 7. Classes e objetos

Use classes para agrupar dados e comportamentos. O método `iniciar` é opcional e funciona como construtor.

```nox
classe Jogador
    funcao iniciar(self, nome, vida)
        self.nome = nome
        self.vida = vida
    fim

    funcao receber_dano(self, dano)
        self.vida = self.vida - dano
        retornar self.vida
    fim
fim

variavel sonic = Jogador("Sonic", 100)
mostrar(sonic.receber_dano(20))
mostrar(sonic.nome)
```

Cada objeto guarda seus próprios atributos. O primeiro parâmetro de todo método precisa ser `self`.

## 8. Separar código em módulos

Crie `matematica.nox` com uma função e importe-a em outro arquivo:

```nox
importar "matematica.nox"
mostrar(dobro(10))
```

O caminho é relativo ao arquivo que faz a importação.

## 9. Entrada e biblioteca padrão

```nox
variavel idade = numero(ler("Qual sua idade? "))
mostrar("Você informou " + texto(idade))
```

Outras funções incluem `tipo`, `absoluto`, `arredondar`, `minimo`, `maximo`, `tamanho`, `chaves` e `valores`.

## 10. Ferramentas

- `nox --verificar ola.nox`: encontra erros de sintaxe sem executar.
- `nox --depurar ola.nox`: avança instrução por instrução.
- `nox --interativo`: abre o terminal interativo.
- `nox --versao`: mostra a versão.

## 11. Testes e exemplos

No repositório, execute os testes com:

```bash
python -m unittest discover -s tests -v
```

A pasta `examples/` contém programas pequenos para estudar recursos individuais.
