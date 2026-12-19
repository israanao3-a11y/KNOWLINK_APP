from __future__ import annotations

from datetime import date
from typing import TYPE_CHECKING

from app.models.enums import Niveau
from app.models.exceptions import AuthorizationError, ValidationError

if TYPE_CHECKING:
    from app.models.administrateur import Administrateur
    from app.models.competence import Competence


class CompetenceMaitrisee:
    """Association entre un Étudiant/Mentor et une Compétence avec niveau et validation."""

    def __init__(
        self,
        competence: Competence,
        niveau: Niveau = Niveau.DEBUTANT,
        validee: bool = False,
        date_obtention: date | None = None,
        id: int | None = None,
    ) -> None:
        self.__id: int | None = id
        self.__competence: Competence = competence
        self.__niveau: Niveau = niveau
        self.__validee: bool = bool(validee)
        self.__date_obtention: date = date_obtention or date.today()

    @property
    def id(self) -> int | None:
        return self.__id

    @property
    def competence(self) -> Competence:
        return self.__competence

    @property
    def niveau(self) -> Niveau:
        return self.__niveau

    @property
    def validee(self) -> bool:
        return self.__validee

    @property
    def date_obtention(self) -> date:
        return self.__date_obtention

    def valider(self, admin: Administrateur) -> None:
        """Valide la compétence maîtrisée via un Administrateur."""
        from app.models.administrateur import Administrateur as AdminCls

        if not isinstance(admin, AdminCls):
            raise AuthorizationError(
                "Seul un administrateur peut valider une compétence."
            )
        self.__validee = True
        self.__date_obtention = date.today()

    def monter_niveau(self) -> Niveau:
        """Fait progresser le niveau de maîtrise d'un palier."""
        ordre = [Niveau.DEBUTANT, Niveau.INTERMEDIAIRE, Niveau.AVANCE, Niveau.EXPERT]
        idx = ordre.index(self.__niveau)
        if idx >= len(ordre) - 1:
            raise ValidationError("La compétence est déjà au niveau maximal (Expert).")
        self.__niveau = ordre[idx + 1]
        self.__date_obtention = date.today()
        return self.__niveau
