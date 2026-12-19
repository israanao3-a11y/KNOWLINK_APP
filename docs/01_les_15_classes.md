# Fiche 1 — Les 15 Classes du Diagramme UML

L'architecture de KNOWLINK implémente fidèlement les 15 classes spécifiées dans les diagrammes UML :

### A. Acteurs (`app/models/`)
1. **`Utilisateur` (`utilisateur.py`)** — Classe abstraite racine (`# id`, `# nom`, `# email`, `- mot_de_passe`, `+ se_connecter()`, `+ get_role()`).
2. **`Etudiant` (`etudiant.py`)** — Hérite de `Utilisateur` (`- niveau`, `- filiere`, `- objectifs`, `+ creer_parcours()`, `+ evaluer(session)`).
3. **`Mentor` (`mentor.py`)** — Hérite de `Etudiant` selon le modèle de mentorat par les pairs (`- disponibilites`, `- _note_moyenne`, `- capacite_max`, `+ accepter_demande()`, `+ animer_session()`).
4. **`Administrateur` (`administrateur.py`)** — Hérite de `Utilisateur` (`- niveau_acces`, `- actions`, `+ valider_competence()`, `+ moderer(contenu)`).

### B. Entités Métier
5. **`Competence` (`competence.py`)** — Compétence académique (`- id`, `- nom`, `- categorie`, `+ prerequis()`, `+ __eq__(autre)`).
6. **`CompetenceMaitrisee` (`competence_maitrisee.py`)** — Classe d'association liant `Etudiant`/`Mentor` et `Competence` (`- niveau`, `- validee`, `- date_obtention`, `+ valider(admin)`, `+ monter_niveau()`).
7. **`Parcours` (`parcours.py`)** — Parcours d'apprentissage (`- id`, `- titre`, `- statut`, `+ ajouter_etape()`, `+ progression()`).
8. **`EtapeParcours` (`etape_parcours.py`)** — Étape ordonnée ciblant une `Competence` (`- ordre`, `- competence_cible`, `- validee`, `+ valider()`, `+ est_atteinte()`).
9. **`Transmission` (`transmission.py`)** — Demande/relation de mentorat (`- apprenant`, `- mentor`, `- statut`, `+ accepter()`, `+ planifier_session()`).
10. **`Session` (`session.py`)** — Séance planifiée (`- date_heure`, `- duree_min`, `- type`, `+ demarrer()`, `+ terminer()`).
11. **`Evaluation` (`evaluation.py`)** — Avis noté d'une session (`- note`, `- commentaire`, `- date`, `+ note: property`, `+ valider_note()`).

### C. Support
12. **`Notification` (`notification.py`)** — Notification utilisateur (`- id`, `- message`, `- lue`, `+ marquer_lue()`, `+ envoyer()`).

### D. Moteur de Recommandation
13. **`MoteurRecommandation` (`moteur_recommandation.py`)** — Classe abstraite (`# mentors`, `# top_n`, `+ recommander(etudiant)`, `+ score(e, m)`).
14. **`RecommandationCompetences`** — Stratégie par correspondance compétences/objectifs (`- poids_niveau`, `- seuil_min`).
15. **`RecommandationReputation`** — Stratégie par note moyenne et nombre d'avis (`- poids_note`, `- min_evaluations`).
