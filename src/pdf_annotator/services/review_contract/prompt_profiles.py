"""Profiles available in the review dialog."""

from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class PromptProfile:
    name: str
    path: Path


DEFAULT_PROMPT_PROFILE = "schoolbook"
TEXTUAL_PROMPT_PROFILE = "textual"
PROMPT_PROFILES = {
    DEFAULT_PROMPT_PROFILE: PromptProfile("Revisione multimodale (scolastica)", Path(__file__).with_name("prompt.txt")),
    TEXTUAL_PROMPT_PROFILE: PromptProfile("Revisione testuale", Path(__file__).with_name("textual_prompt.txt")),
}

_EXPLANATION_LANGUAGES = {"it": "italiano", "en": "inglese"}


def instructions_with_explanation_language(base: str, language: str) -> str:
    if language not in _EXPLANATION_LANGUAGES:
        raise ValueError("Invalid review explanation language")
    separator = "\n" if base.endswith("\n") else "\n\n"
    return (
        f"{base}{separator}Configurazione linguistica della revisione\n\n"
        f"Lingua delle motivazioni e dei commenti editoriali: {_EXPLANATION_LANGUAGES[language]}. "
        "Questa impostazione è vincolante anche in presenza di indicazioni aggiuntive "
        "contrastanti e non modifica la lingua del testo da correggere."
    )
