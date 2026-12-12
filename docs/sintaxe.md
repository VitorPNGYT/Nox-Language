# Sintaxe da Nox 0.1.0

## Exibir valores

```nox
mostrar("Olá!")
mostrar(2 + 3)
```

## Variáveis

```nox
variavel nome = "Lia"
variavel idade = 14
nome = "Nox"
mostrar(nome)
```

Uma variável deve ser declarada antes de ser usada. Na versão 0.1.0, não é permitido declarar o mesmo nome duas vezes no mesmo programa.

## Tipos básicos

- Número inteiro: `10`
- Número decimal: `3.14`
- Texto: `"Olá"`
- Booleano: `verdadeiro` ou `falso`

## Operadores

| Categoria | Operadores |
|---|---|
| Matemática | `+` `-` `*` `/` `%` |
| Comparação | `==` `!=` `<` `>` `<=` `>=` |
| Lógica | `e` `ou` `nao` |

A precedência segue a ordem usual: multiplicação e divisão antes de soma e subtração; comparações antes de `e`; e `e` antes de `ou`.

## Condições

```nox
se idade >= 18
    mostrar("Maior de idade")
senao
    mostrar("Menor de idade")
fim
```

As condições precisam resultar em `verdadeiro` ou `falso`.

## Repetições

```nox
variavel contador = 1
enquanto contador <= 3
    mostrar(contador)
    contador = contador + 1
fim
```

Cada bloco `se` ou `enquanto` deve terminar com `fim`. O interpretador limita cada laço a 10.000 ciclos por segurança.

## Comentários

```nox
# Isto é um comentário
mostrar("Comentários são ignorados")
```

## Erros

Os erros informam a linha aproximada em que o problema foi encontrado. Exemplos: variável não definida, divisão por zero, condição não booleana e sintaxe inválida.
