from __future__ import annotations

from datetime import datetime
from typing import TYPE_CHECKING

from app.models.exceptions import ValidationError

if TYPE_CHECKING:
    from app.models.utilisateur import Utilisateur


class Notification:
    """Notification associée à un Utilisateur."""

    def __init__(
        self,
        id: int,
        message: str,
        lue: bool = False,
        date_creation: datetime | None = None,
    ) -> None:
        if not message or not message.strip():
            raise ValidationError("Le message de notification ne peut pas être vide.")
        self.__id: int = int(id)
        self.__message: str = message.strip()
        self.__lue: bool = bool(lue)
        self.__date_creation: datetime = date_creation or datetime.now()

    @property
    def id(self) -> int:
        return self.__id

    @property
    def message(self) -> str:
        return self.__message

    @property
    def lue(self) -> bool:
        return self.__lue

    @property
    def date_creation(self) -> datetime:
        return self.__date_creation

    def marquer_lue(self) -> None:
        """Marque la notification comme lue."""
        self.__lue = True

    def envoyer(self, destinataire: Utilisateur | None = None) -> None:
        """Envoie la notification à un utilisateur cible."""
        if destinataire is not None:
            destinataire.ajouter_notification(self)
