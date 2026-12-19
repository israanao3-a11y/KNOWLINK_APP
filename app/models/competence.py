from __future__ import annotations

from app.models.enums import Categorie
from app.models.exceptions import ValidationError


class Competence:
    """Entité métier représentant une compétence académique ou technique."""

    def __init__(
        self,
        id: int,
        nom: str,
        categorie: Categorie = Categorie.AUTRE,
        prerequis_list: list[Competence] | None = None,
    ) -> None:
        if not nom or not nom.strip():
            raise ValidationError("Le nom de la compétence ne peut pas être vide.")
        self.__id: int = int(id)
        self.__nom: str = nom.strip()
        self.__categorie: Categorie = categorie
        self.__prerequis: list[Competence] = list(prerequis_list) if prerequis_list else []

    @property
    def id(self) -> int:
        return self.__id

    @property
    def nom(self) -> str:
        return self.__nom

    @nom.setter
    def nom(self, value: str) -> None:
        if not value or not value.strip():
            raise ValidationError("Le nom de la compétence ne peut pas être vide.")
        self.__nom = value.strip()

    @property
    def categorie(self) -> Categorie:
        return self.__categorie

    def prerequis(self) -> list[Competence]:
        """Retourne la liste des compétences prérequises (méthode UML)."""
        return list(self.__prerequis)

    def ajouter_prerequis(self, competence: Competence) -> None:
        if competence != self and competence not in self.__prerequis:
            self.__prerequis.append(competence)

    def __eq__(self, autre: object) -> bool:
        if not isinstance(autre, Competence):
            return False
        if self.__id and autre.__id:
            return self.__id == autre.__id
        return self.__nom.lower() == autre.__nom.lower()

    def __hash__(self) -> int:
        return hash(self.__id if self.__id else self.__nom.lower())

    def __repr__(self) -> str:
        return f"Competence(id={self.__id}, nom='{self.__nom}', categorie={self.__categorie.name})"
