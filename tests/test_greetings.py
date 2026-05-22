from app.core.greetings import build_greeting


def test_build_greeting_with_name() -> None:
    assert build_greeting("Estela") == "Olá, Estela! O ambiente está funcionando."


def test_build_greeting_with_blank_name() -> None:
    assert build_greeting("   ") == "Olá, mundo! O ambiente está funcionando."
