# Nox Language

**Nox** é uma linguagem de programação interpretada, com sintaxe em português e interpretador escrito em Python.

> Estado: versão de desenvolvimento **0.5.0-dev**.

## Executar

Requer Python 3.10 ou superior. O núcleo não usa dependências externas. Para instalar o comando `nox` no ambiente Python:

```bash
python -m pip install .
nox --versao
```

```bash
python nox.py examples/ola_mundo.nox
```

No Android, execute pelo Pydroid 3. A IDE Android própria está no planejamento e ainda não faz parte desta versão.

## Primeiro programa

```nox
mostrar("Olá, mundo!")
variavel nome = "Nox"
mostrar(nome)
```

## Recursos da versão 0.5.0-dev

- Saída com `mostrar(expressao)`
- Variáveis e atribuição
- Números, textos, booleanos e listas
- Operações matemáticas, comparações e lógica
- Condições `se/senao/fim` e laços `enquanto/fim` e `para/fim`
- Controle de laço com `interromper` e `continuar`
- Funções com parâmetros, escopo local e `retornar`
- Classes, objetos independentes, atributos, construtores `iniciar` e métodos com `self`
- Listas com leitura, alteração, `adicionar()` e `tamanho()`
- Dicionários com chaves de texto e funções `chaves()`, `valores()` e `contem()`
- Biblioteca padrão com `tipo()`, `texto()`, `numero()`, `absoluto()`, `arredondar()`, `minimo()`, `maximo()`, `inserir()` e `remover()`
- Importação de módulos com `importar "arquivo.nox"`
- Depurador interativo com `--depurar`
- Verificação de sintaxe com `--verificar`
- Terminal interativo com `--interativo`
- Entrada de dados com `ler()`
- Importação de módulos com `importar "arquivo.nox"`
- Verificação de sintaxe com `python nox.py --verificar arquivo.nox`
- Comentários com `#`
- Erros com indicação de linha e rastreamento de chamadas de funções
- Limites configuráveis de repetições e chamadas pela API Python
- Benchmark reprodutível e tokens otimizados com `slots`

## Exemplo

```nox
funcao dobro(numero)
    retornar numero * 2
fim

variavel valores = [2, 4, 6]
adicionar(valores, dobro(5))
mostrar(valores[3])
mostrar(tamanho(valores))
```

## Documentação

- [Primeiros passos](docs/primeiros_passos.md)
- [Especificação da linguagem](docs/especificacao.md)
- [Política de versões](docs/versionamento.md)
- [Referência de sintaxe](docs/sintaxe.md)
- [Roteiro de desenvolvimento](ROADMAP.md)

## Estrutura

- `nox.py`: ponto de entrada e compatibilidade da CLI.
- `noxlang/`: lexer, parser, interpretador, runtime, erros e REPL.
- `examples/`: programas de exemplo.
- `benchmarks/`: medições simples de desempenho.
- `tests/`: testes automatizados.
- `docs/`: documentação da sintaxe.

## Verificar sintaxe sem executar

```bash
python nox.py --verificar examples/ola_mundo.nox
```

## Executar testes

```bash
python -m unittest discover -s tests -v
```

## Limitações atuais

Ainda não há herança, métodos estáticos, propriedades, exceções capturáveis em Nox, tipagem estática ou IDE própria. O REPL é textual, os módulos são arquivos locais e a linguagem continua interpretada.

## Licença

MIT. Consulte `LICENSE`.
