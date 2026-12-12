# Checklist de pré-lançamento — Nox 1.0.0

Este documento acompanha a preparação da primeira versão estável. Marque um item somente depois de executar e registrar a validação correspondente.

## Estado inicial

- [x] Repositório público e licença MIT presente.
- [x] Versão de desenvolvimento identificada como `0.5.0-dev`.
- [x] CI existente para Python 3.10, 3.11, 3.12 e 3.13.
- [x] Testes automatizados existentes para o núcleo da linguagem.
- [ ] Nenhuma release ou tag estável publicada prematuramente.

## Qualidade do núcleo

- [ ] Revisar lexer e parser para entradas inválidas e mensagens de erro.
- [ ] Revisar escopos, funções, classes, métodos e construtores.
- [ ] Revisar coleções, módulos, REPL, depurador e biblioteca padrão.
- [ ] Cobrir limites de execução e casos extremos com testes.
- [ ] Verificar que exemplos documentados executam corretamente.
- [ ] Confirmar que a suíte inteira passa em todas as versões de Python suportadas.

## Instalação e distribuição

- [ ] Construir o pacote wheel.
- [ ] Construir o pacote sdist.
- [ ] Validar os metadados do pacote e o comando `nox`.
- [ ] Testar instalação limpa a partir do wheel.
- [ ] Confirmar que os arquivos necessários estão incluídos na distribuição.

## Android / Pydroid 3

- [ ] Abrir o repositório no Pydroid 3 ou copiar os arquivos do projeto.
- [ ] Executar `python nox.py examples/ola_mundo.nox`.
- [ ] Executar exemplos com funções, listas, dicionários e classes.
- [ ] Testar `--verificar` e o modo interativo.
- [ ] Registrar versão do Android/Pydroid e resultados observados.
- [ ] Corrigir problemas encontrados e repetir os testes.

## Documentação e lançamento

- [ ] Congelar a especificação da linguagem para 1.0.0.
- [ ] Atualizar README e guia de instalação com resultados reais.
- [ ] Atualizar CHANGELOG com a data e as mudanças finais.
- [ ] Confirmar que CI está verde no commit de lançamento.
- [ ] Atualizar a versão do pacote e `noxlang.__version__` para `1.0.0`.
- [ ] Criar tag anotada `v1.0.0`.
- [ ] Criar GitHub Release com notas de lançamento e arquivos de distribuição.

## Regra de publicação

A release estável só pode ser criada quando todos os itens obrigatórios estiverem concluídos. Até lá, manter a versão como desenvolvimento e não publicar a tag `v1.0.0`.
