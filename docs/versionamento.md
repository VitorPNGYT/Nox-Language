# Política de versões da Nox

A Nox usa versionamento semântico no formato **MAJOR.MINOR.PATCH** depois da versão 1.0.0.

## Antes da versão 1.0.0

A série `0.x` é de desenvolvimento. Recursos, sintaxe e APIs podem mudar entre versões menores. Versões de pré-lançamento usam sufixos como `0.5.0.dev0`.

## A partir da versão 1.0.0

- **MAJOR**: mudanças incompatíveis na sintaxe, semântica ou API pública.
- **MINOR**: novos recursos compatíveis com programas existentes.
- **PATCH**: correções de erros e ajustes sem mudanças incompatíveis.

## Lançamentos

1. Atualizar `CHANGELOG.md`.
2. Executar a suíte de testes em todas as versões Python suportadas.
3. Verificar e executar todos os exemplos.
4. Atualizar a versão em `pyproject.toml` e `noxlang/__init__.py`.
5. Criar uma tag Git no formato `vMAJOR.MINOR.PATCH`.
6. Publicar notas com recursos, correções e limitações conhecidas.

## Compatibilidade

A versão de desenvolvimento é testada automaticamente com Python 3.10, 3.11, 3.12 e 3.13. Compatibilidade com Android/Pydroid 3 também exige teste manual em dispositivo real antes de ser anunciada como garantida.
