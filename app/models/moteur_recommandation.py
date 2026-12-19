from __future__ import annotations

from abc import ABC, abstractmethod
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from app.models.etudiant import Etudiant
    from app.models.mentor import Mentor


class MoteurRecommandation(ABC):
    """Classe abstraite définissant l'interface du moteur de recommandation."""

    def __init__(self, mentors: list[Mentor], top_n: int = 5) -> None:
        self._mentors: list[Mentor] = list(mentors)
        self._top_n: int = max(1, int(top_n))

    @property
    def mentors(self) -> list[Mentor]:
        return list(self._mentors)

    @property
    def top_n(self) -> int:
        return self._top_n

    @abstractmethod
    def recommander(self, etudiant: Etudiant) -> list[tuple[Mentor, float]]:
        """Retourne les top_n mentors triés par score décroissant pour l'étudiant."""
        raise NotImplementedError

    @abstractmethod
    def score(self, e: Etudiant, m: Mentor) -> float:
        """Calcule un score de pertinence entre l'étudiant e et le mentor m."""
        raise NotImplementedError


class RecommandationCompetences(MoteurRecommandation):
    """Stratégie de recommandation basée sur la compatibilité des compétences et objectifs."""

    def __init__(
        self,
        mentors: list[Mentor],
        top_n: int = 5,
        poids_niveau: float = 0.25,
        seuil_min: float = 0.1,
    ) -> None:
        super().__init__(mentors, top_n)
        self.__poids_niveau: float = float(poids_niveau)
        self.__seuil_min: float = float(seuil_min)

    @property
    def poids_niveau(self) -> float:
        return self.__poids_niveau

    @property
    def seuil_min(self) -> float:
        return self.__seuil_min

    def score(self, e: Etudiant, m: Mentor) -> float:
        """
        Score entre 0.0 et 100.0 basé sur :
        1. Correspondance entre objectifs/étapes de parcours de l'étudiant et compétences du mentor.
        2. Niveau de maîtrise du mentor (pondéré par poids_niveau) et validation officielle.
        3. Disponibilité et capacité restante du mentor.
        """
        if e.id == m.id:
            return 0.0
        if m.nb_apprenants_actifs >= m.capacite_max:
            return 0.0

        mentor_comps = m.competences_maitrisees
        if not mentor_comps:
            return 0.0

        # Mots-clés cibles issus des objectifs et des étapes de parcours non atteintes
        mots_cles: set[str] = set()
        for obj in e.objectifs:
            for token in obj.lower().replace(",", " ").split():
                if len(token) >= 2:
                    mots_cles.add(token)

        competences_cibles: set[str] = set()
        for p in e.parcours:
            for etape in p.etapes:
                if not etape.est_atteinte():
                    competences_cibles.add(etape.competence_cible.nom.lower())
                    for token in etape.competence_cible.nom.lower().split():
                        if len(token) >= 2:
                            mots_cles.add(token)

        if not mots_cles and not competences_cibles:
            # Fallback : score basé sur la richesse et le niveau des compétences du mentor
            base = sum(cm.niveau.value for cm in mentor_comps) / (len(mentor_comps) * 4.0)
            return round(min(100.0, base * 60.0), 2)

        correspondances = 0.0
        bonus_niveau = 0.0
        bonus_validation = 0.0

        for cm in mentor_comps:
            nom_comp = cm.competence.nom.lower()
            cat_comp = cm.competence.categorie.value.lower()
            exact_match = nom_comp in competences_cibles
            keyword_match = any(
                kw in nom_comp or kw in cat_comp for kw in mots_cles
            )
            if exact_match or keyword_match:
                correspondances += 1.5 if exact_match else 1.0
                bonus_niveau += (cm.niveau.value / 4.0) * self.__poids_niveau * 4.0
                if cm.validee:
                    bonus_validation += 0.2

        if correspondances == 0:
            return 0.0

        denominateur = max(1.0, len(competences_cibles) + len(e.objectifs) * 0.5)
        ratio_couverture = min(1.0, correspondances / denominateur)
        score_brut = (ratio_couverture * 65.0) + min(25.0, bonus_niveau * 12.0) + min(10.0, bonus_validation * 5.0)
        return round(min(100.0, score_brut), 2)

    def recommander(self, etudiant: Etudiant) -> list[tuple[Mentor, float]]:
        resultats: list[tuple[Mentor, float]] = []
        seuil_pct = self.__seuil_min * 100.0 if self.__seuil_min <= 1.0 else self.__seuil_min
        for mentor in self._mentors:
            s = self.score(etudiant, mentor)
            if s >= seuil_pct:
                resultats.append((mentor, s))
        resultats.sort(key=lambda item: item[1], reverse=True)
        return resultats[: self._top_n]


class RecommandationReputation(MoteurRecommandation):
    """Stratégie de recommandation basée sur la réputation et les évaluations des mentors."""

    def __init__(
        self,
        mentors: list[Mentor],
        top_n: int = 5,
        poids_note: float = 0.8,
        min_evaluations: int = 1,
    ) -> None:
        super().__init__(mentors, top_n)
        self.__poids_note: float = float(poids_note)
        self.__min_evaluations: int = max(0, int(min_evaluations))

    @property
    def poids_note(self) -> float:
        return self.__poids_note

    @property
    def min_evaluations(self) -> int:
        return self.__min_evaluations

    def score(self, e: Etudiant, m: Mentor) -> float:
        """
        Score entre 0.0 et 100.0 basé sur :
        1. Note moyenne du mentor (/5) pondérée par poids_note.
        2. Volume d'évaluations (confiance statistique) et respect de min_evaluations.
        3. Capacité restante.
        """
        if e.id == m.id:
            return 0.0
        if m.nb_apprenants_actifs >= m.capacite_max:
            return 0.0
        if m.nb_evaluations < self.__min_evaluations:
            return 0.0
        if m.note_moyenne <= 0.0:
            return 0.0

        composante_note = (m.note_moyenne / 5.0) * 100.0 * self.__poids_note
        confiance_volume = min(1.0, m.nb_evaluations / 5.0) * 100.0 * (1.0 - self.__poids_note)
        return round(min(100.0, composante_note + confiance_volume), 2)

    def recommander(self, etudiant: Etudiant) -> list[tuple[Mentor, float]]:
        resultats: list[tuple[Mentor, float]] = []
        for mentor in self._mentors:
            s = self.score(etudiant, mentor)
            if s > 0.0:
                resultats.append((mentor, s))
        resultats.sort(key=lambda item: (item[1], item[0].nb_evaluations), reverse=True)
        return resultats[: self._top_n]
