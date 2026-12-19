# Fiche 6 — Le Moteur de Recommandation Intelligent

Le moteur calcule un score de pertinence sur **100** pour chaque mentor disponible (`nb_apprenants_actifs < capacite_max` et `e.id != m.id`).

## 1. `RecommandationCompetences`
- Analyse les **objectifs** de l'étudiant et les **compétences cibles** des étapes non encore atteintes de ses parcours.
- Calcule :
  - La couverture des compétences du mentor par rapport aux besoins de l'étudiant (`65%` max).
  - Un bonus de niveau de maîtrise (`DEBUTANT=1` à `EXPERT=4`) pondéré par `poids_niveau` (`25%` max).
  - Un bonus pour les compétences officiellement validées par l'administrateur (`10%` max).
- Filtre les scores inférieurs à `seuil_min` et trie par ordre décroissant.

## 2. `RecommandationReputation`
- Exclut les mentors ayant moins de `min_evaluations` avis vérifiés.
- Combine :
  - La note moyenne normalisée `(note_moyenne / 5.0) * 100 * poids_note`.
  - Un indice de confiance lié au volume d'évaluations `min(1.0, nb_evaluations / 5.0) * 100 * (1 - poids_note)`.
- Trie par score décroissant puis par nombre d'évaluations.
