from __future__ import annotations

from typing import TYPE_CHECKING

from app.models.exceptions import ValidationError

if TYPE_CHECKING:
    from app.models.competence import Competence


class EtapeParcours:
    """Étape ordonnée d'un Parcours ciblant une Compétence."""

    def __init__(
        self,
        ordre: int,
        competence_cible: Competence,
        validee: bool = False,
        id: int | None = None,
    ) -> None:
        if ordre < 1:
            raise ValidationError("L'ordre d'une étape doit être >= 1.")
        self.__id: int | None = id
        self.__ordre: int = int(ordre)
        self.__competence_cible: Competence = competence_cible
        self.__validee: bool = bool(validee)

    @property
    def id(self) -> int | None:
        return self.__id

    @property
    def ordre(self) -> int:
        return self.__ordre

    @property
    def competence_cible(self) -> Competence:
        return self.__competence_cible

    @property
    def validee(self) -> bool:
        return self.__validee

    def valider(self) -> None:
        """Marque l'étape comme validée."""
        self.__validee = True

    def est_atteinte(self) -> bool:
        """Indique si l'étape cible est atteinte."""
        return self.__validee
