class KnowlinkError(Exception):
    """Exception de base pour l'ensemble du domaine métier KNOWLINK."""


class AuthenticationError(KnowlinkError):
    """Levée lors d'un échec d'authentification."""


class AuthorizationError(KnowlinkError):
    """Levée lorsqu'un acteur tente une action non autorisée pour son rôle."""


class ValidationError(KnowlinkError):
    """Levée lorsque des données métier sont invalides."""


class NoteInvalideError(ValidationError):
    """Levée lorsqu'une note d'évaluation n'est pas comprise entre 1 et 5."""


class CapaciteMentorAtteinteError(KnowlinkError):
    """Levée lorsqu'un mentor a atteint sa capacité maximale d'apprenants."""


class TransitionStatutInvalideError(KnowlinkError):
    """Levée lors d'une transition de statut interdite (Transmission, Session, Parcours)."""


class ParcoursInvalideError(ValidationError):
    """Levée lorsqu'un parcours ne respecte pas les invariants UML (ex: 1..* étapes)."""
