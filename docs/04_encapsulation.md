# Fiche 4 — L'Encapsulation

L'encapsulation protège l'intégrité des données internes des objets grâce aux attributs privés (`__attribut`), protégés (`_attribut`) et aux accesseurs `@property` / `@setter`.

## Exemples concrets dans KNOWLINK
1. **Mot de passe (`Utilisateur.__mot_de_passe`)** : attribut privé stockant uniquement le hash PBKDF2-SHA256 généré par `generate_password_hash`. Aucun getter ne renvoie le mot de passe en clair ; seule la méthode `se_connecter()` vérifie la correspondance.
2. **Note d'évaluation (`Evaluation.__note`)** : protégée par `@property` et `@note.setter` qui appellent `valider_note()`. Toute note hors `[1, 5]` ou non entière lève immédiatement `NoteInvalideError`.
3. **Capacité et note moyenne (`Mentor`)** : `capacite_max` impose `>= 1` et `note_moyenne` impose `0.0 <= value <= 5.0` via leurs setters respectifs.
4. **Collections encapsulées** : les propriétés comme `notifications`, `parcours`, `etapes`, `actions` retournent une copie (`list(...)`) pour empêcher toute modification externe non contrôlée.
