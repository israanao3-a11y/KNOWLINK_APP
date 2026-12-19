from __future__ import annotations

from datetime import datetime
from typing import TYPE_CHECKING

from app.models.enums import Statut, TypeSession
from app.models.exceptions import TransitionStatutInvalideError, ValidationError

if TYPE_CHECKING:
    from app.models.evaluation import Evaluation


class Session:
    """Session de mentorat planifiée dans le cadre d'une Transmission."""

    def __init__(
        self,
        date_heure: datetime,
        duree_min: int,
        type: TypeSession = TypeSession.VISIO,
        statut: Statut = Statut.EN_ATTENTE,
        id: int | None = None,
    ) -> None:
        if duree_min < 15 or duree_min > 480:
            raise ValidationError("La durée d'une session doit être entre 15 et 480 min.")
        self.__id: int | None = id
        self.__date_heure: datetime = date_heure
        self.__duree_min: int = int(duree_min)
        self.__type: TypeSession = type
        self.__statut: Statut = statut
        self.__evaluations: list[Evaluation] = []

    @property
    def id(self) -> int | None:
        return self.__id

    @property
    def date_heure(self) -> datetime:
        return self.__date_heure

    @property
    def duree_min(self) -> int:
        return self.__duree_min

    @property
    def type(self) -> TypeSession:
        return self.__type

    @property
    def statut(self) -> Statut:
        return self.__statut

    @property
    def evaluations(self) -> list[Evaluation]:
        return list(self.__evaluations)

    def demarrer(self) -> None:
        """Démarre une session planifiée (EN_ATTENTE -> EN_COURS)."""
        if self.__statut != Statut.EN_ATTENTE:
            raise TransitionStatutInvalideError(
                f"Impossible de démarrer une session au statut {self.__statut.value}."
            )
        self.__statut = Statut.EN_COURS

    def terminer(self) -> None:
        """Termine une session en cours (EN_COURS -> TERMINE)."""
        if self.__statut != Statut.EN_COURS:
            raise TransitionStatutInvalideError(
                f"Impossible de terminer une session au statut {self.__statut.value}."
            )
        self.__statut = Statut.TERMINE

    def ajouter_evaluation(self, evaluation: Evaluation) -> None:
        self.__evaluations.append(evaluation)
