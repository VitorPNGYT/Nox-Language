# Nox Language

**Nox** é uma linguagem de programação interpretada, com sintaxe em português e um interpretador escrito em Python.

> Estado: versão inicial de desenvolvimento **0.1.0**.

## Executar

Requer Python 3.10 ou superior. Não há dependências externas.

```bash
python nox.py examples/ola_mundo.nox
```

No Android, o interpretador também pode ser executado pelo Pydroid 3, informando o caminho do arquivo `.nox` nos argumentos ou chamando `executar()` em um pequeno script Python.

## Primeiro programa

```nox
mostrar("Olá, mundo!")

variavel nome = "Nox"
mostrar(nome)
```

## Recursos da versão 0.1.0

- Saída com `mostrar(expressao)`
- Variáveis com `variavel nome = valor`
- Reatribuição com `nome = valor`
- Números inteiros e decimais, textos e booleanos
- Operações matemáticas: `+`, `-`, `*`, `/`, `%`
- Comparações: `==`, `!=`, `<`, `>`, `<=`, `>=`
- Lógica: `e`, `ou`, `nao`
- Condições: `se`, `senao`, `fim`
- Repetição: `enquanto`, `fim`
- Comentários iniciados por `#`
- Mensagens de erro com número da linha

## Exemplo

```nox
variavel pontos = 3

enquanto pontos > 0
    mostrar(pontos)
    pontos = pontos - 1
fim

se pontos == 0
    mostrar("Fim!")
senao
    mostrar("Ainda há pontos.")
fim
```

## Estrutura

- `nox.py`: analisador léxico, analisador sintático e interpretador.
- `examples/`: programas de exemplo.
- `tests/`: testes automatizados.
- `docs/`: documentação da sintaxe.

## Limitações atuais

Esta é uma versão inicial para aprendizado e experimentação. Ainda não possui funções definidas pelo usuário, listas, módulos, classes, depurador ou compilador. O interpretador aplica um limite de repetições para evitar loops acidentais intermináveis.

## Licença

MIT. Consulte o arquivo `LICENSE`.
