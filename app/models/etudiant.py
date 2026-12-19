from __future__ import annotations

from typing import TYPE_CHECKING

from app.models.enums import NiveauEtude, Statut
from app.models.exceptions import AuthorizationError, ValidationError
from app.models.utilisateur import Utilisateur

if TYPE_CHECKING:
    from app.models.competence_maitrisee import CompetenceMaitrisee
    from app.models.etape_parcours import EtapeParcours
    from app.models.evaluation import Evaluation
    from app.models.parcours import Parcours
    from app.models.session import Session


class Etudiant(Utilisateur):
    """Acteur Étudiant héritant de Utilisateur."""

    def __init__(
        self,
        id: int,
        nom: str,
        email: str,
        mot_de_passe: str,
        niveau: NiveauEtude = NiveauEtude.L3,
        filiere: str = "Informatique & IA",
        objectifs: list[str] | None = None,
        already_hashed: bool = False,
    ) -> None:
        super().__init__(id, nom, email, mot_de_passe, already_hashed=already_hashed)
        self.__niveau: NiveauEtude = niveau
        self.__filiere: str = filiere.strip() if filiere else "Général"
        self.__objectifs: list[str] = list(objectifs) if objectifs else []
        self._parcours: list[Parcours] = []
        self._competences_maitrisees: list[CompetenceMaitrisee] = []

    @property
    def niveau(self) -> NiveauEtude:
        return self.__niveau

    @niveau.setter
    def niveau(self, value: NiveauEtude) -> None:
        if not isinstance(value, NiveauEtude):
            raise ValidationError("Niveau d'étude invalide.")
        self.__niveau = value

    @property
    def filiere(self) -> str:
        return self.__filiere

    @filiere.setter
    def filiere(self, value: str) -> None:
        if not value or not value.strip():
            raise ValidationError("La filière ne peut pas être vide.")
        self.__filiere = value.strip()

    @property
    def objectifs(self) -> list[str]:
        return list(self.__objectifs)

    @objectifs.setter
    def objectifs(self, value: list[str]) -> None:
        self.__objectifs = [o.strip() for o in value if o and o.strip()]

    @property
    def parcours(self) -> list[Parcours]:
        return list(self._parcours)

    @property
    def competences_maitrisees(self) -> list[CompetenceMaitrisee]:
        return list(self._competences_maitrisees)

    def ajouter_competence_maitrisee(self, comp_m: CompetenceMaitrisee) -> None:
        self._competences_maitrisees.append(comp_m)

    def get_role(self) -> str:
        return "etudiant"

    def creer_parcours(
        self,
        titre: str,
        etapes: list[EtapeParcours] | None = None,
        parcours_id: int = 0,
    ) -> Parcours:
        """Crée un parcours d'apprentissage et l'associe à l'étudiant."""
        from app.models.parcours import Parcours

        nouveau_parcours = Parcours(
            id=parcours_id,
            titre=titre,
            statut=Statut.EN_COURS,
            etapes=etapes,
        )
        self._parcours.append(nouveau_parcours)
        return nouveau_parcours

    def evaluer(self, session: Session, note: int, commentaire: str = "") -> Evaluation:
        """Évalue une session terminée et retourne l'objet Evaluation créé."""
        from app.models.evaluation import Evaluation

        if session.statut != Statut.TERMINE:
            raise AuthorizationError(
                "Impossible d'évaluer une session qui n'est pas terminée."
            )
        evaluation = Evaluation(note=note, commentaire=commentaire)
        session.ajouter_evaluation(evaluation)
        return evaluation
