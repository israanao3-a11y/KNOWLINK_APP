from __future__ import annotations

from abc import ABC, abstractmethod
from typing import TYPE_CHECKING

from werkzeug.security import check_password_hash, generate_password_hash

from app.models.exceptions import ValidationError

if TYPE_CHECKING:
    from app.models.notification import Notification


class Utilisateur(ABC):
    """Classe abstraite représentant tout acteur du système KNOWLINK."""

    def __init__(
        self,
        id: int,
        nom: str,
        email: str,
        mot_de_passe: str,
        already_hashed: bool = False,
    ) -> None:
        if not nom or not nom.strip():
            raise ValidationError("Le nom de l'utilisateur ne peut pas être vide.")
        if not email or "@" not in email:
            raise ValidationError("Adresse email invalide.")
        if not mot_de_passe:
            raise ValidationError("Le mot de passe ne peut pas être vide.")

        # Attributs protégés (#) selon le diagramme UML
        self._id: int = id
        self._nom: str = nom.strip()
        self._email: str = email.strip().lower()

        # Attribut privé (-) selon le diagramme UML
        self.__mot_de_passe: str = (
            mot_de_passe if already_hashed else generate_password_hash(mot_de_passe)
        )

        # Composition 1 Utilisateur ◆─── 0..* Notification
        self._notifications: list[Notification] = []

    @property
    def id(self) -> int:
        return self._id

    @property
    def nom(self) -> str:
        return self._nom

    @nom.setter
    def nom(self, value: str) -> None:
        if not value or not value.strip():
            raise ValidationError("Le nom ne peut pas être vide.")
        self._nom = value.strip()

    @property
    def email(self) -> str:
        return self._email

    @email.setter
    def email(self, value: str) -> None:
        if not value or "@" not in value:
            raise ValidationError("Adresse email invalide.")
        self._email = value.strip().lower()

    @property
    def mot_de_passe_hash(self) -> str:
        """Retourne uniquement le hash sécurisé (jamais le mot de passe en clair)."""
        return self.__mot_de_passe

    @property
    def notifications(self) -> list[Notification]:
        return list(self._notifications)

    def ajouter_notification(self, notification: Notification) -> None:
        self._notifications.append(notification)

    def se_connecter(self, mot_de_passe_saisi: str) -> bool:
        """Vérifie le mot de passe saisi par rapport au hash stocké."""
        if not mot_de_passe_saisi:
            return False
        return check_password_hash(self.__mot_de_passe, mot_de_passe_saisi)

    @abstractmethod
    def get_role(self) -> str:
        """Retourne le rôle concret de l'utilisateur (polymorphisme)."""
        raise NotImplementedError
