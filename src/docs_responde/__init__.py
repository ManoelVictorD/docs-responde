"""Docs Responde — respostas fundamentadas nos documentos da empresa."""

from .assistente import Assistente
from .ingestao import carregar
from .modelos import Resposta, Trecho

__all__ = ["Assistente", "Resposta", "Trecho", "carregar"]
__version__ = "1.0.0"
