from __future__ import annotations


def build_greeting(name: str) -> str:
    """Return a friendly greeting."""
    clean_name = name.strip() or "mundo"
    return f"Olá, {clean_name}! O ambiente está funcionando."
