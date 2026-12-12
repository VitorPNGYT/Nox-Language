# Sintaxe da Nox 0.5.0-dev

A Nox é interpretada e usa palavras-chave em português. Cada instrução termina no fim da linha; blocos terminam com `fim`.

## Saída e variáveis

```nox
mostrar("Olá!")
variavel nome = "Nox"
variavel pontos = 10
pontos = pontos + 5
mostrar(pontos)
```

Uma variável precisa ser declarada antes do uso. Não declare duas vezes o mesmo nome no mesmo escopo.

## Tipos e operadores

Tipos básicos: números inteiros e decimais, textos, booleanos (`verdadeiro`, `falso`) e listas.

| Categoria | Operadores |
|---|---|
| Matemática | `+` `-` `*` `/` `%` |
| Comparação | `==` `!=` `<` `>` `<=` `>=` |
| Lógica | `e` `ou` `nao` |

## Condições e repetição

```nox
se pontos >= 10
    mostrar("Você conseguiu!")
senao
    mostrar("Continue tentando.")
fim

variavel contador = 0
enquanto contador < 3
    mostrar(contador)
    contador = contador + 1
fim
```

Condições precisam resultar em `verdadeiro` ou `falso`. Cada laço tem limite de 10.000 ciclos.

## Funções

Declare funções com `funcao`, informe parâmetros entre parênteses e encerre com `fim`. Use `retornar` para devolver um valor.

```nox
funcao somar(a, b)
    retornar a + b
fim

mostrar(somar(4, 6))
```

Funções têm escopo local para parâmetros e variáveis declaradas dentro delas. Uma função sem `retornar` devolve `nulo` (representado internamente por None).

## Listas

Listas usam colchetes, separam valores por vírgulas e começam no índice zero.

```nox
variavel frutas = ["maçã", "uva"]
mostrar(frutas[0])
frutas[1] = "pera"
adicionar(frutas, "banana")
mostrar(tamanho(frutas))
```

- `tamanho(lista)`: devolve a quantidade de itens. Também aceita texto.
- `adicionar(lista, valor)`: acrescenta um item ao final.
- `lista[indice]`: lê um item.
- `lista[indice] = valor`: substitui um item existente.

Índices precisam ser inteiros e estar dentro dos limites da lista.

## Entrada de dados

```nox
variavel nome = ler("Qual é seu nome? ")
mostrar("Olá, " + nome)
```

`ler()` aceita zero ou um texto de mensagem e devolve o que foi digitado como texto.

## Comentários

```nox
# Esta linha é ignorada
mostrar("Comentários começam com #")
```

## Limites e erros

O interpretador limita laços a 10.000 ciclos e chamadas de função a 100 níveis. Erros de sintaxe e execução incluem o número da linha sempre que possível.

## Módulos

Use `importar` com o caminho entre aspas para executar outro arquivo Nox. O caminho é relativo ao arquivo que contém a instrução.

Arquivo `matematica.nox`:

```nox
funcao dobro(numero)
    retornar numero * 2
fim
```

Arquivo `principal.nox`:

```nox
importar "matematica.nox"
mostrar(dobro(8))
```

Cada módulo é carregado uma vez por execução. Importações circulares são detectadas e informadas.

## Verificar sintaxe

Para analisar um arquivo sem executar suas instruções:

```bash
python nox.py --verificar programa.nox
```

Se o arquivo estiver sintaticamente correto, o interpretador informa `Sintaxe válida.`.

## Dicionários

Dicionários armazenam valores associados a chaves de texto.

```nox
variavel jogador = {"nome": "Sonic", "vidas": 3}
mostrar(jogador["nome"])
jogador["vidas"] = 5
mostrar(tamanho(jogador))
mostrar(chaves(jogador))
mostrar(valores(jogador))
mostrar(contem(jogador, "nome"))
```

- `tamanho(dicionario)`: quantidade de pares.
- `chaves(dicionario)`: lista de chaves.
- `valores(dicionario)`: lista de valores.
- `contem(dicionario, chave)`: verifica se a chave existe.

Chaves precisam ser textos e não podem se repetir na declaração literal.

## Terminal interativo

Inicie uma sessão persistente com:

```bash
python nox.py --interativo
```

Digite instruções no prompt `nox>`. Blocos com `funcao`, `se` e `enquanto` podem ocupar várias linhas e terminam em `fim`. Use `:ajuda` e `:sair` para consultar comandos e encerrar.

## Organização interna

O núcleo agora está dividido no pacote `noxlang`: lexer, parser, interpretador, erros, runtime e REPL. O arquivo `nox.py` permanece como ponto de entrada compatível.

## Biblioteca padrão

A Nox inclui funções internas para trabalhar com tipos, números e coleções:

| Função | Uso |
|---|---|
| `tipo(valor)` | Identifica o tipo do valor. |
| `texto(valor)` | Converte um valor em texto. |
| `numero(valor)` | Converte texto numérico em número. |
| `absoluto(numero)` | Retorna o valor absoluto. |
| `arredondar(numero, casas)` | Arredonda um número. |
| `minimo(a, b, ...)` / `maximo(a, b, ...)` | Menor ou maior número. |
| `inserir(lista, indice, valor)` | Insere um item na lista. |
| `remover(lista, indice)` | Remove e devolve um item. |
| `remover(dicionario, chave)` | Remove e devolve um valor. |

Exemplo:

```nox
variavel preco = numero("19.90")
mostrar(arredondar(preco * 1.1, 2))
```

## Laço `para` e controle de iteração

Use `para` para percorrer listas, textos ou chaves de dicionários. `interromper` encerra o laço atual e `continuar` avança para a próxima iteração.

```nox
variavel numeros = [1, 2, 3, 4, 5]
para numero_atual em numeros
    se numero_atual == 2
        continuar
    fim
    se numero_atual == 5
        interromper
    fim
    mostrar(numero_atual)
fim
```

Os laços `para` e `enquanto` compartilham o limite máximo de iterações por laço.

## Depurador passo a passo

Execute um arquivo em modo de depuração:

```bash
python nox.py --depurar programa.nox
```

Antes de cada instrução, o depurador mostra a linha e o tipo de comando. Controles disponíveis:

- Enter: executar a próxima instrução.
- `c`: continuar sem pausas.
- `v`: mostrar as variáveis atuais.
- `q`: encerrar a depuração.

O depurador acompanha instruções, não cada operação interna de uma expressão.

## Rastreamento de chamadas

Quando um erro acontece dentro de uma função, a mensagem inclui o caminho das chamadas que levaram ao erro, com o nome das funções e as linhas de chamada. Isso ajuda a localizar a origem de falhas em programas com várias funções.

## Classes e objetos

Classes definem modelos para criar objetos. Os métodos são declarados com `funcao` dentro do bloco da classe. Todo método recebe `self` como primeiro parâmetro. O método opcional `iniciar` é chamado automaticamente ao criar um objeto.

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
mostrar(sonic.nome)
mostrar(sonic.receber_dano(25))
sonic.vida = 50
mostrar(sonic.vida)
```

- Cada chamada de classe cria uma instância independente. Duas instâncias diferentes não são iguais apenas por terem os mesmos atributos.
- Atributos são criados por atribuição, como `self.nome = nome`.
- Métodos são chamados com ponto, como `sonic.receber_dano(10)`.
- `tipo(objeto)` devolve `"objeto"` e `texto(objeto)` devolve uma representação como `"<objeto Jogador>"`.
- O método `iniciar` pode ser omitido se o objeto não precisar de inicialização.
- Classes só podem ser declaradas no escopo global.
- Todo método precisa declarar `self` como primeiro parâmetro.
- Herança, métodos estáticos, propriedades e encapsulamento ainda não fazem parte da linguagem.
- Métodos e atributos não podem compartilhar o mesmo nome.

## Limites configuráveis pela API Python

Os limites padrão são 10.000 repetições por laço e 100 chamadas de função aninhadas. Ao integrar o interpretador em outro programa Python, eles podem ser ajustados:

```python
from noxlang import executar

executar(
    "mostrar(42)",
    limite_repeticoes=5000,
    limite_chamadas=50,
)
```

Os dois valores precisam ser inteiros positivos.
