from __future__ import annotations

from datetime import datetime

from app.models.exceptions import NoteInvalideError


class Evaluation:
    """Évaluation d'une Session de mentorat par un Étudiant."""

    def __init__(
        self,
        note: int,
        commentaire: str = "",
        date: datetime | None = None,
        id: int | None = None,
    ) -> None:
        self.__id: int | None = id
        self.__note: int = self.valider_note(note)
        self.__commentaire: str = commentaire.strip() if commentaire else ""
        self.__date: datetime = date or datetime.now()

    @property
    def id(self) -> int | None:
        return self.__id

    @property
    def note(self) -> int:
        return self.__note

    @note.setter
    def note(self, value: int) -> None:
        self.__note = self.valider_note(value)

    @property
    def commentaire(self) -> str:
        return self.__commentaire

    @property
    def date(self) -> datetime:
        return self.__date

    def valider_note(self, note: int) -> int:
        """Valide que la note est un entier compris entre 1 et 5 inclus."""
        if not isinstance(note, int) or isinstance(note, bool) or not (1 <= note <= 5):
            raise NoteInvalideError("La note doit être un entier compris entre 1 et 5.")
        return note
