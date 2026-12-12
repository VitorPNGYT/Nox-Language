# Como contribuir

Obrigado pelo interesse em contribuir com a Nox!

## Relatar problemas
- Verifique se já existe uma issue sobre o problema.
- Informe a versão do Python e a versão da Nox.
- Inclua um exemplo pequeno de código `.nox` que reproduza o comportamento.
- Nunca inclua senhas, tokens ou dados pessoais em relatos.

## Propor mudanças
1. Faça um fork do repositório.
2. Crie uma branch para sua alteração.
3. Mantenha as mudanças focadas e documentadas.
4. Adicione ou atualize testes quando alterar o comportamento.
5. Execute os testes com:

```bash
python -m unittest discover -s tests -v
```

6. Abra um pull request explicando o que mudou e por quê.

## Diretrizes
- Prefira nomes e mensagens em português, seguindo a linguagem.
- Não adicione dependências sem necessidade.
- Preserve compatibilidade com a versão mínima de Python documentada.
- Seja respeitoso nas discussões e revisões.

A Nox ainda está em desenvolvimento inicial. Propostas de mudanças na sintaxe devem ser discutidas antes de implementações grandes.
