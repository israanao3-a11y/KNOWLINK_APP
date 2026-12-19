# Fiche 3 — Le Polymorphisme

Le polymorphisme permet de manipuler des objets de classes différentes via une **interface commune**.

## 1. Polymorphisme des Rôles (`get_role()`)
Chaque sous-classe concrète de `Utilisateur` implémente `get_role()` :
- `Etudiant.get_role()` retourne `"etudiant"`
- `Mentor.get_role()` retourne `"mentor"`
- `Administrateur.get_role()` retourne `"administrateur"`

Dans `KnowlinkService.inscrire_utilisateur()`, la méthode `domain_user.get_role()` est appelée de façon uniforme sans tester le type concret avec `isinstance`.

## 2. Polymorphisme du Moteur de Recommandation (`Strategy Pattern`)
Dans `KnowlinkService.recommander_mentors(etudiant_id, strategie)` :
```python
moteur: MoteurRecommandation
if strategie == "reputation":
    moteur = RecommandationReputation(mentors=mentors_domain, top_n=top_n)
else:
    moteur = RecommandationCompetences(mentors=mentors_domain, top_n=top_n)

classement = moteur.recommander(etudiant_domain)
```
Le contrôleur appelle `moteur.recommander(etudiant_domain)` sans connaître l'algorithme concret exécuté.
