# Sintaxe da Nox 0.2.0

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
