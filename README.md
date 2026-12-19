# KNOWLINK — Plateforme Académique de Mentorat Intelligent

> **« Connect. Learn. Share. Grow. »**  
> Projet de fin de module **Python Avancé (IA S3)** — Université Abdelmalek Essaâdi • EST Tétouan (2026-2027)

---

## 1. Objectifs et Problématique

### Problématique
Dans l'enseignement supérieur, les étudiants rencontrent souvent des difficultés à structurer leur apprentissage autonome et à identifier des pairs ou mentors compétents disponibles pour les accompagner sur des notions précises (Python avancé, UML, Machine Learning, Flask, etc.).

### Objectifs de KNOWLINK
KNOWLINK résout cette problématique en offrant une plateforme web complète permettant :
- Aux **Étudiants** de définir leurs objectifs, créer des parcours d'apprentissage par étapes, suivre leur progression, recevoir des recommandations intelligentes de mentors, envoyer des demandes et évaluer leurs sessions.
- Aux **Mentors** (modélisés comme des étudiants expérimentés dans le diagramme UML) de gérer leurs compétences et disponibilités, accepter des demandes, planifier et animer des sessions et suivre leur réputation.
- Aux **Administrateurs** de valider les compétences déclarées, modérer les contenus et superviser l'activité globale de la plateforme.

---

## 2. Technologies Utilisées

- **Langage** : Python 3.12 (POO avancée : `ABC`, `@abstractmethod`, `@property`, `Enum`, exceptions personnalisées)
- **Modélisation** : UML (15 classes métier + diagramme de cas d'utilisation)
- **Backend Web** : Flask 3.1 (Blueprints, Jinja2, sessions sécurisées, protection CSRF, contrôle d'accès RBAC)
- **Base de données** : SQLite via Flask-SQLAlchemy
- **Frontend** : HTML5, CSS3 (Design System Navy / Violet / Lavender), JavaScript, Lucide Icons, Chart.js
- **Tests** : `pytest`

---

## 3. Installation et Exécution

```bash
# 1. Installer les dépendances
pip install -r requirements.txt

# 2. Lancer l'application (initialise automatiquement instance/knowlink.db et les données démo)
python run.py
```

L'application est accessible sur : `http://127.0.0.1:5000`

### Comptes de Démonstration
| Rôle | Email | Mot de passe |
|---|---|---|
| **Étudiant** | `youssef@knowlink.ma` | `Etudiant123!` |
| **Mentor** | `nadia@knowlink.ma` | `Mentor123!` |
| **Administrateur** | `admin@knowlink.ma` | `Admin123!` |

---

## 4. Exécution des Tests

```bash
pytest -v
```

---

## 5. Architecture du Projet

```text
KNOWLINK/
├── run.py                          # Point d'entrée Flask
├── config.py                       # Configuration Dev & Test
├── requirements.txt                # Dépendances Python
├── pytest.ini                      # Configuration pytest
├── docs/                           # Documentation détaillée pour la soutenance (8 fiches)
├── tests/                          # Suite de tests unitaires et d'intégration
└── app/
    ├── __init__.py                 # Factory Flask create_app()
    ├── database.py                 # Modèles SQLAlchemy & seed_database()
    ├── security.py                 # RBAC (@role_required) & CSRF
    ├── models/                     # Les 15 classes UML + Enums + Exceptions
    ├── services/business_logic.py  # Couche métier reliant POO et SQLite
    ├── routes/                     # Blueprints (public, auth, student, mentor, admin, recommendations)
    ├── templates/                  # Pages Jinja2 (27+ vues)
    └── static/                     # CSS, JS et illustrations 3D
```
