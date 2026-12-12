# Especificação da linguagem Nox 0.5.0-dev

Este documento descreve a sintaxe e os comportamentos definidos para a versão de desenvolvimento atual. Mudanças incompatíveis ainda podem ocorrer antes da versão 1.0.0.

## 1. Arquivos e codificação

- Arquivos-fonte usam a extensão `.nox`.
- A codificação recomendada é UTF-8.
- Cada instrução termina no fim da linha.
- Blocos são encerrados pela palavra-chave `fim`.
- Comentários começam com `#` e vão até o fim da linha.

## 2. Tipos

| Tipo | Exemplos |
|---|---|
| Inteiro | `0`, `42`, `-8` |
| Decimal | `3.14`, `0.5` |
| Texto | `"Nox"`, `'Olá'` |
| Booleano | `verdadeiro`, `falso` |
| Lista | `[1, 2, 3]` |
| Dicionário | `{"nome": "Nox"}` |
| Objeto | instância de uma classe Nox |
| Nulo | retorno de função sem valor explícito |

Índices de listas começam em zero. Chaves de dicionários são textos.

## 3. Gramática resumida (EBNF)

```ebnf
programa       = { instrucao } ;
instrucao      = mostrar | declaracao | atribuicao | funcao | classe | retornar
               | condicional | enquanto | para | importar
               | interromper | continuar | chamada ;
classe         = "classe", identificador, { funcao }, "fim" ;
atributo       = expressao, ".", identificador ;
metodo         = atributo, "(", [ argumentos ], ")" ;
mostrar        = "mostrar", "(", expressao, ")" ;
declaracao     = "variavel", identificador, "=", expressao ;
atribuicao     = identificador, [ "[", expressao, "]" ], "=", expressao
               | atributo, "=", expressao ;
funcao         = "funcao", identificador, "(", [ parametros ], ")", { instrucao }, "fim" ;
parametros     = identificador, { ",", identificador } ;
retornar       = "retornar", [ expressao ] ;
condicional    = "se", expressao, { instrucao },
                 [ "senao", { instrucao } ], "fim" ;
enquanto       = "enquanto", expressao, { instrucao }, "fim" ;
para           = "para", identificador, "em", expressao, { instrucao }, "fim" ;
importar       = "importar", texto ;
interromper    = "interromper" ;
continuar      = "continuar" ;
chamada        = identificador, "(", [ argumentos ], ")" ;
argumentos     = expressao, { ",", expressao } ;
expressao      = literal | identificador | lista | dicionario
               | chamada | acesso | atributo | unaria | binaria ;
lista          = "[", [ argumentos ], "]" ;
dicionario     = "{", [ texto, ":", expressao, { ",", texto, ":", expressao } ], "}" ;
acesso         = expressao, "[", expressao, "]" ;
```

A gramática acima é uma visão de referência. A precedência dos operadores está definida na seção seguinte.

## 4. Operadores e precedência

Da menor para a maior precedência:

1. `ou`
2. `e`
3. `==`, `!=`, `<`, `>`, `<=`, `>=`
4. `+`, `-`
5. `*`, `/`, `%`
6. Operadores unários `nao`, `+`, `-`
7. Chamada de função, acesso por índice e acesso a atributos.

Operadores binários são avaliados da esquerda para a direita dentro do mesmo nível de precedência. `e` e `ou` usam avaliação de curto-circuito.

## 5. Escopo e funções

- Parâmetros e variáveis declaradas dentro de uma função são locais àquela chamada.
- Atribuir a uma variável global existente dentro de uma função altera o valor global.
- Funções podem retornar valores com `retornar`.
- Chamadas aceitam a quantidade exata de argumentos declarados.
- A profundidade máxima padrão de chamadas é 100.

## 6. Classes e objetos

Classes são declaradas no escopo global com `classe Nome ... fim`. O corpo contém apenas métodos declarados com `funcao`. Todo método recebe `self` como primeiro parâmetro. Ao chamar uma classe, uma instância independente é criada e o método opcional `iniciar` recebe os argumentos do construtor. Atributos são armazenados por instância e acessados com ponto. Instâncias diferentes têm identidade própria, mesmo quando seus atributos são iguais. `tipo(objeto)` devolve `"objeto"`. Não há herança, métodos estáticos, propriedades ou controle de acesso nesta versão.

## 7. Coleções

- Listas aceitam valores de tipos diferentes.
- Dicionários usam chaves de texto.
- `para` percorre itens de listas e textos, e chaves de dicionários.
- `interromper` e `continuar` só podem ser usados dentro de laços.
- Laços têm limite padrão de 10.000 iterações.
- A API Python permite configurar os limites de repetições e profundidade de chamadas.

## 8. Módulos

`importar "arquivo.nox"` carrega um arquivo relativo ao arquivo que contém a instrução. Cada caminho é carregado uma vez por execução. Dependências circulares são detectadas.

## 9. Biblioteca padrão

As funções internas documentadas em [sintaxe.md](sintaxe.md) fazem parte da linguagem. Nomes internos são reservados para funções do programador.

## 10. Interface de linha de comando

- `nox arquivo.nox`: executa um arquivo.
- `nox --verificar arquivo.nox`: verifica a sintaxe.
- `nox --depurar arquivo.nox`: executa passo a passo.
- `nox --interativo`: inicia o REPL.
- `nox --versao`: mostra a versão instalada.

## 11. Limites conhecidos antes da 1.0

A linguagem ainda não define herança, exceções capturáveis pelo código Nox, tipagem estática, compilação nativa ou uma IDE própria. Estes itens não fazem parte da especificação estável 1.0 até serem implementados, testados e documentados.
