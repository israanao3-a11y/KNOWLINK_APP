# Fiche 2 — Les Relations d'Héritage

KNOWLINK utilise deux hiérarchies d'héritage majeures conformes au diagramme UML :

## 1. Hiérarchie des Acteurs
```text
Utilisateur (abstraite)
├── Administrateur
└── Etudiant
    └── Mentor
```
- **`Etudiant(Utilisateur)`** et **`Administrateur(Utilisateur)`** héritent des attributs communs (`_id`, `_nom`, `_email`, `__mot_de_passe`) et de la méthode `se_connecter()`.
- **`Mentor(Etudiant)`** : conformément à la flèche d'héritage du diagramme UML, un `Mentor` **est un** `Etudiant` expérimenté. Il hérite donc automatiquement de `niveau`, `filiere`, `objectifs`, `parcours` et `competences_maitrisees`, tout en ajoutant `disponibilites`, `_note_moyenne`, `capacite_max`, `accepter_demande()` et `animer_session()`.

## 2. Hiérarchie du Moteur de Recommandation
```text
MoteurRecommandation (abstraite)
├── RecommandationCompetences
└── RecommandationReputation
```
Les deux stratégies concrètes héritent des attributs protégés `# mentors` et `# top_n` et spécialisent les méthodes `score(e, m)` et `recommander(etudiant)`.
