# Nox Language

**Nox** é uma linguagem de programação interpretada, com sintaxe em português e interpretador escrito em Python.

> Estado atual: **0.5.0-dev**. Ainda não é uma versão estável.

## Requisitos

- Python 3.10 ou superior.
- Nenhuma dependência externa em tempo de execução.

## Instalação e execução

No computador ou terminal Python:

```bash
python -m pip install .
nox --versao
```

Também é possível executar diretamente a partir do repositório:

```bash
python nox.py examples/ola_mundo.nox
```

### Android / Pydroid 3

O núcleo foi escrito em Python e não depende de bibliotecas externas em tempo de execução. Para testar no Pydroid 3, abra ou clone o repositório, navegue até a pasta do projeto e execute:

```bash
python nox.py examples/ola_mundo.nox
```

A compatibilidade com versões e configurações específicas do Pydroid 3 ainda precisa ser validada em dispositivos reais. A IDE Android própria não faz parte desta versão.

## Primeiro programa

```nox
mostrar("Olá, mundo!")
variavel nome = "Nox"
mostrar(nome)
```

## Recursos implementados em 0.5.0-dev

- Saída com `mostrar(expressao)`.
- Variáveis, atribuição e tipos básicos: números, textos, booleanos e nulo.
- Operações matemáticas, comparações e lógica com `e`, `ou` e `nao`.
- Condições `se/senao/fim`.
- Laços `enquanto/fim` e `para/fim`, com `interromper` e `continuar`.
- Funções com parâmetros, escopo local e `retornar`.
- Listas e dicionários.
- Classes, objetos independentes, atributos, construtores `iniciar` e métodos com `self`.
- Biblioteca padrão: `tamanho`, `adicionar`, `ler`, `chaves`, `valores`, `contem`, `tipo`, `texto`, `numero`, `absoluto`, `arredondar`, `minimo`, `maximo`, `inserir` e `remover`.
- Importação de módulos locais com `importar "arquivo.nox"`.
- Depurador interativo com `--depurar`.
- Verificação de sintaxe sem executar o programa com `--verificar`.
- Terminal interativo com `--interativo`.
- Erros com indicação de linha e rastreamento de chamadas.
- Limites configuráveis de repetições e chamadas pela API Python.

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
- [Checklist de lançamento 1.0.0](RELEASE_CHECKLIST.md)

## Estrutura do projeto

- `nox.py`: ponto de entrada e interface de linha de comando.
- `noxlang/`: lexer, parser, interpretador, runtime, erros e REPL.
- `examples/`: programas de exemplo.
- `benchmarks/`: medições de desempenho.
- `tests/`: testes automatizados.
- `docs/`: documentação da linguagem.

## Verificar sintaxe

```bash
python nox.py --verificar examples/ola_mundo.nox
```

## Executar testes

```bash
python -m unittest discover -s tests -v
```

## Limitações conhecidas

A versão atual não oferece herança, métodos estáticos, propriedades, exceções capturáveis em Nox ou tipagem estática. Os módulos são arquivos locais, o REPL é textual e a linguagem continua interpretada. Não existe IDE própria para Android ou desktop.

## Licença

Distribuída sob a licença MIT. Consulte o arquivo [LICENSE](LICENSE).
