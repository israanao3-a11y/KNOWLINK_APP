from __future__ import annotations

from typing import TYPE_CHECKING

from app.models.enums import Statut
from app.models.exceptions import ParcoursInvalideError, ValidationError

if TYPE_CHECKING:
    from app.models.etape_parcours import EtapeParcours


class Parcours:
    """Parcours d'apprentissage personnalisé composé de 1..* EtapeParcours."""

    def __init__(
        self,
        id: int,
        titre: str,
        statut: Statut = Statut.EN_COURS,
        etapes: list[EtapeParcours] | None = None,
    ) -> None:
        if not titre or not titre.strip():
            raise ValidationError("Le titre du parcours ne peut pas être vide.")
        self.__id: int = int(id)
        self.__titre: str = titre.strip()
        self.__statut: Statut = statut
        self.__etapes: list[EtapeParcours] = list(etapes) if etapes else []

    @property
    def id(self) -> int:
        return self.__id

    @property
    def titre(self) -> str:
        return self.__titre

    @titre.setter
    def titre(self, value: str) -> None:
        if not value or not value.strip():
            raise ValidationError("Le titre du parcours ne peut pas être vide.")
        self.__titre = value.strip()

    @property
    def statut(self) -> Statut:
        return self.__statut

    @statut.setter
    def statut(self, value: Statut) -> None:
        self.__statut = value

    @property
    def etapes(self) -> list[EtapeParcours]:
        return sorted(self.__etapes, key=lambda e: e.ordre)

    def ajouter_etape(self, etape: EtapeParcours) -> None:
        """Ajoute une étape au parcours (composition 1 ◆─── 1..*)."""
        self.__etapes.append(etape)
        self._actualiser_statut()

    def progression(self) -> float:
        """Calcule le pourcentage d'étapes atteintes (0.0 à 100.0)."""
        if not self.__etapes:
            return 0.0
        atteintes = sum(1 for e in self.__etapes if e.est_atteinte())
        return round((atteintes / len(self.__etapes)) * 100.0, 1)

    def verifier_multiplicite(self) -> None:
        """Vérifie la contrainte UML 1..* étapes sur un parcours actif."""
        if len(self.__etapes) < 1:
            raise ParcoursInvalideError(
                "Un parcours doit contenir au moins une étape (multiplicité 1..*)."
            )

    def _actualiser_statut(self) -> None:
        if self.__etapes and all(e.est_atteinte() for e in self.__etapes):
            self.__statut = Statut.TERMINE
        elif self.__statut == Statut.TERMINE:
            self.__statut = Statut.EN_COURS
