# Fiche 8 — Base de Données SQLite et Relations

La persistance repose sur SQLite (`instance/knowlink.db`) via SQLAlchemy (`app/database.py`).

## Tables et Clés Étrangères
- `utilisateurs` : stocke les acteurs (`role` = `etudiant`, `mentor`, `administrateur`).
- `competences` : référentiel des compétences.
- `competences_maitrisees` : FK `utilisateur_id -> utilisateurs.id` et `competence_id -> competences.id`.
- `parcours` : FK `etudiant_id -> utilisateurs.id`.
- `etapes_parcours` : FK `parcours_id -> parcours.id` (suppression en cascade) et `competence_id -> competences.id`.
- `transmissions` : FK `apprenant_id -> utilisateurs.id`, `mentor_id -> utilisateurs.id`, `competence_id -> competences.id`.
- `sessions` : FK `transmission_id -> transmissions.id` (cascade).
- `evaluations` : FK `session_id -> sessions.id` (cascade) et `auteur_id -> utilisateurs.id`.
- `notifications` : FK `utilisateur_id -> utilisateurs.id` (cascade).
- `moderation_logs` : FK `admin_id -> utilisateurs.id`.
