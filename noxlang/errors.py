"""Erros e sinais internos da linguagem Nox."""

class ErroNox(Exception):
    """Erro apresentado ao programador Nox."""

class RetornoNox(Exception):
    """Controle interno para encerrar uma função com um valor."""

class InterromperNox(Exception):
    """Interrompe o laço atual."""


class ContinuarNox(Exception):
    """Avança para a próxima iteração do laço atual."""
