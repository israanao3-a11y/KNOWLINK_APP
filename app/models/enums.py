from enum import Enum


class NiveauEtude(Enum):
    """Niveau académique d'un étudiant."""

    L1 = "Licence 1"
    L2 = "Licence 2"
    L3 = "Licence 3"
    M1 = "Master 1"
    M2 = "Master 2"
    DOCTORAT = "Doctorat"
    AUTRE = "Autre"


class Niveau(Enum):
    """Niveau de maîtrise d'une compétence."""

    DEBUTANT = 1
    INTERMEDIAIRE = 2
    AVANCE = 3
    EXPERT = 4

    @property
    def label(self) -> str:
        labels = {
            Niveau.DEBUTANT: "Débutant",
            Niveau.INTERMEDIAIRE: "Intermédiaire",
            Niveau.AVANCE: "Avancé",
            Niveau.EXPERT: "Expert",
        }
        return labels[self]


class Categorie(Enum):
    """Catégorie thématique d'une compétence."""

    PROGRAMMATION = "Programmation"
    INTELLIGENCE_ARTIFICIELLE = "Intelligence Artificielle"
    DATA_SCIENCE = "Data Science"
    MATHEMATIQUES = "Mathématiques"
    SYSTEMES_RESEAUX = "Systèmes & Réseaux"
    GENIE_LOGICIEL = "Génie Logiciel"
    SOFT_SKILLS = "Soft Skills"
    AUTRE = "Autre"


class Statut(Enum):
    """Statut partagé pour Parcours, Transmission et Session."""

    EN_ATTENTE = "En attente"
    ACCEPTEE = "Acceptée"
    REFUSEE = "Refusée"
    EN_COURS = "En cours"
    TERMINE = "Terminé"
    ANNULEE = "Annulée"


class TypeSession(Enum):
    """Format d'une session de mentorat."""

    VISIO = "Visioconférence"
    PRESENTIEL = "Présentiel"
    ATELIER = "Atelier pratique"
    REVUE_CODE = "Revue de code"
