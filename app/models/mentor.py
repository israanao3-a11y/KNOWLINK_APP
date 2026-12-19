from __future__ import annotations

from typing import TYPE_CHECKING

from app.models.enums import NiveauEtude
from app.models.etudiant import Etudiant
from app.models.exceptions import CapaciteMentorAtteinteError, ValidationError

if TYPE_CHECKING:
    from app.models.evaluation import Evaluation
    from app.models.session import Session
    from app.models.transmission import Transmission


class Mentor(Etudiant):
    """
    Acteur Mentor héritant d'Etudiant (modèle de mentorat par les pairs du diagramme UML).
    Possède en plus des disponibilités, une note moyenne et une capacité d'accueil.
    """

    def __init__(
        self,
        id: int,
        nom: str,
        email: str,
        mot_de_passe: str,
        niveau: NiveauEtude = NiveauEtude.M2,
        filiere: str = "Intelligence Artificielle",
        objectifs: list[str] | None = None,
        disponibilites: list[str] | None = None,
        note_moyenne: float = 0.0,
        capacite_max: int = 5,
        already_hashed: bool = False,
    ) -> None:
        super().__init__(
            id=id,
            nom=nom,
            email=email,
            mot_de_passe=mot_de_passe,
            niveau=niveau,
            filiere=filiere,
            objectifs=objectifs,
            already_hashed=already_hashed,
        )
        if capacite_max < 1:
            raise ValidationError("La capacité maximale doit être d'au moins 1.")
        self.__disponibilites: list[str] = list(disponibilites) if disponibilites else []
        self._note_moyenne: float = float(note_moyenne)
        self.__capacite_max: int = int(capacite_max)
        self._nb_apprenants_actifs: int = 0
        self._nb_evaluations: int = 0

    @property
    def disponibilites(self) -> list[str]:
        return list(self.__disponibilites)

    @disponibilites.setter
    def disponibilites(self, value: list[str]) -> None:
        self.__disponibilites = [d.strip() for d in value if d and d.strip()]

    @property
    def note_moyenne(self) -> float:
        return round(self._note_moyenne, 2)

    @note_moyenne.setter
    def note_moyenne(self, value: float) -> None:
        if not 0.0 <= value <= 5.0:
            raise ValidationError("La note moyenne doit être comprise entre 0 et 5.")
        self._note_moyenne = float(value)

    @property
    def capacite_max(self) -> int:
        return self.__capacite_max

    @capacite_max.setter
    def capacite_max(self, value: int) -> None:
        if value < 1:
            raise ValidationError("La capacité maximale doit être d'au moins 1.")
        self.__capacite_max = int(value)

    @property
    def nb_evaluations(self) -> int:
        return self._nb_evaluations

    @nb_evaluations.setter
    def nb_evaluations(self, value: int) -> None:
        self._nb_evaluations = max(0, int(value))

    @property
    def nb_apprenants_actifs(self) -> int:
        return self._nb_apprenants_actifs

    @nb_apprenants_actifs.setter
    def nb_apprenants_actifs(self, value: int) -> None:
        self._nb_apprenants_actifs = max(0, int(value))

    def get_role(self) -> str:
        return "mentor"

    def accepter_demande(self, transmission: Transmission) -> None:
        """Accepte une demande de mentorat si la capacité le permet."""
        if self._nb_apprenants_actifs >= self.__capacite_max:
            raise CapaciteMentorAtteinteError(
                f"Le mentor {self.nom} a atteint sa capacité maximale ({self.__capacite_max})."
            )
        transmission.accepter()
        self._nb_apprenants_actifs += 1

    def animer_session(self, session: Session) -> None:
        """Démarre l'animation d'une session planifiée."""
        session.demarrer()

    def recalculer_note_moyenne(self, evaluations: list[Evaluation]) -> float:
        """Recalcule et met à jour la note moyenne à partir des évaluations."""
        if not evaluations:
            self._note_moyenne = 0.0
            self._nb_evaluations = 0
            return 0.0
        total = sum(ev.note for ev in evaluations)
        self._nb_evaluations = len(evaluations)
        self._note_moyenne = round(total / self._nb_evaluations, 2)
        return self._note_moyenne
