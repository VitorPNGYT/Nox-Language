# Histórico de alterações

As mudanças relevantes do projeto são registradas neste arquivo.

## [0.5.0-dev] - Em desenvolvimento

### Adicionado
- Núcleo dividido em pacote Python instalável `noxlang`.
- Comando de terminal `nox` e opção `--versao`.
- Depurador interativo com execução passo a passo, inspeção de variáveis e modo contínuo.
- Rastreamento de chamadas de funções nas mensagens de erro.
- Especificação inicial em EBNF, guia de primeiros passos e política de versionamento.
- CI expandido para Python 3.10, 3.11, 3.12 e 3.13.
- Suíte ampliada para 51 testes automatizados, incluindo classes, métodos, construtores e casos inválidos.
- Classes e objetos com atributos por instância, construtor opcional `iniciar` e métodos com `self`.
- Limites de repetição e chamadas configuráveis pela API Python.
- Tokens e objetos internos otimizados com `dataclass(slots=True)` e benchmark reprodutível.
- REPL com suporte a blocos de classe em múltiplas linhas.
- CI compila os módulos e executa o benchmark em Python 3.10 a 3.13.
- Laço `para`, `interromper` e `continuar`.
- CI instala o pacote e executa exemplos de ponta a ponta.

## Em desenvolvimento após 0.2.0

### Adicionado
- Núcleo reorganizado em módulos: lexer, parser, interpretador, runtime, erros e REPL.
- Terminal interativo com estado persistente e blocos de múltiplas linhas.
- Dicionários com chaves de texto e funções internas para chaves, valores e consulta de existência.
- Biblioteca padrão inicial para tipos, conversões, operações numéricas e manipulação de coleções.
- Laço `para` para listas, textos e dicionários, com `interromper` e `continuar`.

### Adicionado
- Importação de módulos Nox por caminhos relativos, com cache por execução e detecção de ciclos.
- Verificação sintática sem executar o programa (`--verificar`).
- Testes para importação de módulos e verificação de sintaxe.

## [0.2.0] - 2026-12-12

### Adicionado
- Funções definidas pelo programador com parâmetros e retorno.
- Escopo local para parâmetros e variáveis declaradas dentro de funções.
- Listas, acesso por índice e alteração de itens.
- Funções internas `tamanho()`, `adicionar()` e `ler()`.
- Limite de profundidade de chamadas de função.
- Testes automatizados para os novos recursos.
- Documentação atualizada da sintaxe 0.2.0.

## [0.1.0] - 2026-12-12

### Adicionado
- Primeiro interpretador da linguagem Nox em Python.
- Comando `mostrar`.
- Declaração de variáveis com `variavel` e atribuição.
- Tipos básicos: números, textos e booleanos.
- Operadores matemáticos, comparações e lógica booleana.
- Estruturas `se/senao/fim` e `enquanto/fim`.
- Mensagens de erro com indicação de linha.
- Exemplos, documentação inicial e testes automatizados.
- Fluxo de integração contínua com GitHub Actions.
