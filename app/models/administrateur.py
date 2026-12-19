from __future__ import annotations

from typing import TYPE_CHECKING

from app.models.exceptions import ValidationError
from app.models.utilisateur import Utilisateur

if TYPE_CHECKING:
    from app.models.competence_maitrisee import CompetenceMaitrisee


class Administrateur(Utilisateur):
    """Acteur Administrateur héritant de Utilisateur."""

    def __init__(
        self,
        id: int,
        nom: str,
        email: str,
        mot_de_passe: str,
        niveau_acces: int = 1,
        actions: list[str] | None = None,
        already_hashed: bool = False,
    ) -> None:
        super().__init__(id, nom, email, mot_de_passe, already_hashed=already_hashed)
        if niveau_acces < 1:
            raise ValidationError("Le niveau d'accès doit être supérieur ou égal à 1.")
        self.__niveau_acces: int = int(niveau_acces)
        self.__actions: list[str] = list(actions) if actions else []

    @property
    def niveau_acces(self) -> int:
        return self.__niveau_acces

    @property
    def actions(self) -> list[str]:
        return list(self.__actions)

    def get_role(self) -> str:
        return "administrateur"

    def valider_competence(self, competence_maitrisee: CompetenceMaitrisee) -> None:
        """Valide une compétence maîtrisée et journalise l'action."""
        competence_maitrisee.valider(self)
        self.__actions.append(
            f"Validation compétence : {competence_maitrisee.competence.nom}"
        )

    def moderer(self, contenu: str, motif: str = "Contenu non conforme") -> str:
        """Modère un contenu signalé et journalise la décision."""
        if not contenu or not contenu.strip():
            raise ValidationError("Le contenu à modérer ne peut pas être vide.")
        decision = f"Modéré ({motif}) : {contenu[:60]}"
        self.__actions.append(decision)
        return decision
