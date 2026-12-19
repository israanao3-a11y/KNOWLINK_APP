# Fiche 7 — Les Routes Flask et Blueprints

L'application est organisée en **6 Blueprints** modulaires dans `app/routes/` :

1. **`public_bp` (`public.py`)** : `/`, `/a-propos`, `/comment-ca-marche`, `/dashboard` (redirection selon rôle).
2. **`auth_bp` (`auth.py`)** : `/auth/inscription`, `/auth/connexion`, `/auth/deconnexion`.
3. **`student_bp` (`student.py`, préfixe `/etudiant`)** : `/dashboard`, `/profil`, `/competences`, `/parcours`, `/mentors`, `/demandes`, `/sessions`, `/evaluations`, `/notifications`.
4. **`mentor_bp` (`mentor.py`, préfixe `/mentor`)** : `/dashboard`, `/profil`, `/competences`, `/demandes`, `/sessions`, `/evaluations`, `/notifications`.
5. **`admin_bp` (`admin.py`, préfixe `/admin`)** : `/dashboard`, `/utilisateurs`, `/validation-competences`, `/moderation`, `/monitoring`.
6. **`recommendations_bp` (`recommendations.py`, préfixe `/recommandations`)** : `/` avec paramètre `?strategie=competences|reputation`.

Chaque route protégée utilise le décorateur `@role_required(...)` (`app/security.py`) et toutes les requêtes `POST` sont protégées par jeton CSRF.
