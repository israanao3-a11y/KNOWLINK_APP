# Fiche 5 — Les Classes Abstraites (`ABC`)

Python fournit le module `abc` (`ABC`, `@abstractmethod`) pour définir des contrats non instanciables directement.

## 1. `Utilisateur(ABC)` (`app/models/utilisateur.py`)
- Empêche l'instanciation d'un utilisateur générique (`TypeError` si on tente `Utilisateur(...)`).
- Impose à toute sous-classe concrète (`Etudiant`, `Mentor`, `Administrateur`) d'implémenter `@abstractmethod def get_role(self) -> str`.

## 2. `MoteurRecommandation(ABC)` (`app/models/moteur_recommandation.py`)
- Définit le contrat commun du moteur de recommandation :
  - `@abstractmethod def recommander(self, etudiant: Etudiant) -> list[tuple[Mentor, float]]`
  - `@abstractmethod def score(self, e: Etudiant, m: Mentor) -> float`
- Garantit que toute nouvelle stratégie ajoutée à l'avenir respecte exactement cette signature.
