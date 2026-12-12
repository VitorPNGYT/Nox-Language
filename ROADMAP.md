# Roteiro de desenvolvimento da Nox

Este roteiro organiza a evolução da linguagem por etapas. Cada etapa deve incluir implementação, testes automatizados e documentação antes de ser considerada concluída.

## 0.2.0 — Recursos fundamentais
- [x] Funções definidas pelo programador, com parâmetros e retorno.
- [x] Listas: criação, leitura, alteração e tamanho.
- [x] Entrada de dados com `ler()`.
- [x] Testes para casos válidos e erros de uso.

## 0.3.0 — Organização de programas
- [x] Separar lexer, parser e interpretador em módulos.
- [x] Importar arquivos Nox com caminhos relativos, cache e detecção de ciclos.
- [x] Definir escopo local e global de variáveis.
- [x] Melhorar mensagens de erro e adicionar rastreamento de chamadas.

## 0.4.0 — Ferramentas da linguagem
- [x] Depurador básico com execução passo a passo e inspeção de variáveis.
- [x] Modo interativo (REPL) textual.
- [x] Verificação de sintaxe sem executar o programa.
- [x] Biblioteca padrão inicial (tipos, conversões, números e coleções).

## 0.5.0 — Recursos avançados
- [x] Dicionários/estruturas de chave e valor.
- [x] Laço `para` e controle de fluxo com `interromper` e `continuar`.
- [x] Classes e objetos com atributos, métodos e construtor `iniciar`.
- [x] Melhorias iniciais de desempenho e limites configuráveis pela API.

## 1.0.0 — Primeira versão estável
- [x] Especificação inicial documentada, ainda sujeita a revisão até a versão estável.
- [ ] Revisar e ampliar a suíte de testes para cobrir recursos, limites, erros e combinações entre recursos.
- [ ] Validar instalação, execução de exemplos e testes em Python 3.10 a 3.13.
- [ ] Validar instalação e execução no Android com Pydroid 3 em dispositivo real.
- [ ] Documentar claramente os requisitos, limitações e procedimentos de instalação.
- [x] Guia para iniciantes e exemplos iniciais.
- [x] Política de versões e compatibilidade documentada.
- [ ] Congelar a especificação 1.0 e registrar eventuais mudanças incompatíveis.
- [ ] Gerar e validar os pacotes de distribuição (wheel e sdist).
- [ ] Publicar changelog final, tag `v1.0.0` e GitHub Release.

## Nox Mobile e Desktop
- [ ] Definir interface do editor e console.
- [ ] Criar aplicativo Android com editor, arquivos e execução.
- [ ] Criar experiência desktop reutilizando o mesmo núcleo.
- [ ] Empacotar e testar em dispositivos reais.

## Critério de conclusão

Nenhum recurso será marcado como pronto apenas por existir no código: precisa ter testes, documentação e um exemplo funcional. A Nox continuará interpretada; compilar para código nativo não é requisito para a versão 1.0.0.

A versão 1.0.0 só deve ser publicada quando todos os itens obrigatórios dessa seção estiverem concluídos e a validação final da CI estiver aprovada.
