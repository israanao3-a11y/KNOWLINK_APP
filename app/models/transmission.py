from __future__ import annotations

from datetime import datetime
from typing import TYPE_CHECKING

from app.models.enums import Statut, TypeSession
from app.models.exceptions import TransitionStatutInvalideError
from app.models.session import Session

if TYPE_CHECKING:
    from app.models.competence import Competence
    from app.models.etudiant import Etudiant
    from app.models.mentor import Mentor


class Transmission:
    """Demande et suivi de mentorat reliant un Étudiant, un Mentor et une Compétence."""

    def __init__(
        self,
        apprenant: Etudiant,
        mentor: Mentor,
        competence: Competence,
        statut: Statut = Statut.EN_ATTENTE,
        id: int | None = None,
    ) -> None:
        self.__id: int | None = id
        self.__apprenant: Etudiant = apprenant
        self.__mentor: Mentor = mentor
        self.__competence: Competence = competence
        self.__statut: Statut = statut
        self.__sessions: list[Session] = []

    @property
    def id(self) -> int | None:
        return self.__id

    @property
    def apprenant(self) -> Etudiant:
        return self.__apprenant

    @property
    def mentor(self) -> Mentor:
        return self.__mentor

    @property
    def competence(self) -> Competence:
        return self.__competence

    @property
    def statut(self) -> Statut:
        return self.__statut

    @property
    def sessions(self) -> list[Session]:
        return list(self.__sessions)

    def accepter(self) -> None:
        """Accepte une demande de mentorat en attente."""
        if self.__statut != Statut.EN_ATTENTE:
            raise TransitionStatutInvalideError(
                f"Impossible d'accepter une demande au statut {self.__statut.value}."
            )
        self.__statut = Statut.ACCEPTEE

    def refuser(self) -> None:
        """Refuse une demande de mentorat en attente."""
        if self.__statut != Statut.EN_ATTENTE:
            raise TransitionStatutInvalideError(
                f"Impossible de refuser une demande au statut {self.__statut.value}."
            )
        self.__statut = Statut.REFUSEE

    def planifier_session(
        self,
        date_heure: datetime,
        duree_min: int,
        type_session: TypeSession = TypeSession.VISIO,
    ) -> Session:
        """Planifie une nouvelle session pour une transmission acceptée."""
        if self.__statut not in (Statut.ACCEPTEE, Statut.EN_COURS):
            raise TransitionStatutInvalideError(
                "Une session ne peut être planifiée que pour une transmission acceptée."
            )
        session = Session(
            date_heure=date_heure,
            duree_min=duree_min,
            type=type_session,
            statut=Statut.EN_ATTENTE,
        )
        self.__sessions.append(session)
        return session
