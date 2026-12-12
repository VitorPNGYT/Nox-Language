"""Erros e sinais internos da linguagem Nox."""

class ErroNox(Exception):
    """Erro apresentado ao programador Nox, com rastreamento de chamadas."""

    def __init__(self, mensagem: str):
        super().__init__(mensagem)
        self.mensagem = mensagem
        self.contexto: list[tuple[str, int]] = []

    def adicionar_contexto(self, funcao: str, linha: int) -> None:
        self.contexto.append((funcao, linha))

    def __str__(self) -> str:
        if not self.contexto:
            return self.mensagem
        pilha = "\\n".join(
            f"  chamada de '{nome}' na linha {linha}"
            for nome, linha in reversed(self.contexto)
        )
        return f"{self.mensagem}\\nRastreamento de chamadas:\\n{pilha}"

class RetornoNox(Exception):
    """Controle interno para encerrar uma função com um valor."""

class InterromperNox(Exception):
    """Interrompe o laço atual."""


class ContinuarNox(Exception):
    """Avança para a próxima iteração do laço atual."""
