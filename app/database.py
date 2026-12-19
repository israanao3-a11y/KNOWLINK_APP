from __future__ import annotations

import json
from datetime import date, datetime, timedelta

from flask_sqlalchemy import SQLAlchemy
from werkzeug.security import generate_password_hash

db = SQLAlchemy()


class UserRecord(db.Model):
    """Table unifiée des utilisateurs (Utilisateur -> Etudiant -> Mentor / Administrateur)."""

    __tablename__ = "utilisateurs"

    id = db.Column(db.Integer, primary_key=True)
    nom = db.Column(db.String(120), nullable=False)
    email = db.Column(db.String(180), unique=True, nullable=False, index=True)
    mot_de_passe_hash = db.Column(db.String(256), nullable=False)
    role = db.Column(db.String(30), nullable=False, default="etudiant")
    actif = db.Column(db.Boolean, nullable=False, default=True)
    bio = db.Column(db.Text, nullable=False, default="")

    # Attributs Etudiant
    niveau_etude = db.Column(db.String(30), nullable=False, default="L3")
    filiere = db.Column(db.String(120), nullable=False, default="Informatique & IA")
    objectifs_json = db.Column(db.Text, nullable=False, default="[]")

    # Attributs Mentor (hérite d'Etudiant)
    disponibilites_json = db.Column(db.Text, nullable=False, default="[]")
    note_moyenne = db.Column(db.Float, nullable=False, default=0.0)
    capacite_max = db.Column(db.Integer, nullable=False, default=5)

    # Attributs Administrateur
    niveau_acces = db.Column(db.Integer, nullable=False, default=1)
    actions_json = db.Column(db.Text, nullable=False, default="[]")

    created_at = db.Column(db.DateTime, default=datetime.now, nullable=False)

    parcours = db.relationship(
        "ParcoursRecord", backref="etudiant", lazy=True, cascade="all, delete-orphan"
    )
    competences_maitrisees = db.relationship(
        "CompetenceMaitriseeRecord",
        backref="utilisateur",
        lazy=True,
        cascade="all, delete-orphan",
    )
    notifications = db.relationship(
        "NotificationRecord",
        backref="utilisateur",
        lazy=True,
        cascade="all, delete-orphan",
        order_by="NotificationRecord.date_creation.desc()",
    )


class CompetenceRecord(db.Model):
    """Table des compétences du référentiel."""

    __tablename__ = "competences"

    id = db.Column(db.Integer, primary_key=True)
    nom = db.Column(db.String(120), unique=True, nullable=False)
    categorie = db.Column(db.String(60), nullable=False, default="PROGRAMMATION")
    description = db.Column(db.Text, nullable=False, default="")
    prerequis_ids_json = db.Column(db.Text, nullable=False, default="[]")


class CompetenceMaitriseeRecord(db.Model):
    """Table d'association entre Utilisateur (Étudiant/Mentor) et Compétence."""

    __tablename__ = "competences_maitrisees"

    id = db.Column(db.Integer, primary_key=True)
    utilisateur_id = db.Column(
        db.Integer, db.ForeignKey("utilisateurs.id"), nullable=False
    )
    competence_id = db.Column(
        db.Integer, db.ForeignKey("competences.id"), nullable=False
    )
    niveau = db.Column(db.String(30), nullable=False, default="DEBUTANT")
    validee = db.Column(db.Boolean, nullable=False, default=False)
    date_obtention = db.Column(db.Date, nullable=False, default=date.today)

    competence = db.relationship("CompetenceRecord", lazy=True)


class ParcoursRecord(db.Model):
    """Table des parcours d'apprentissage."""

    __tablename__ = "parcours"

    id = db.Column(db.Integer, primary_key=True)
    etudiant_id = db.Column(
        db.Integer, db.ForeignKey("utilisateurs.id"), nullable=False
    )
    titre = db.Column(db.String(180), nullable=False)
    statut = db.Column(db.String(30), nullable=False, default="EN_COURS")
    created_at = db.Column(db.DateTime, default=datetime.now, nullable=False)

    etapes = db.relationship(
        "EtapeParcoursRecord",
        backref="parcours",
        lazy=True,
        cascade="all, delete-orphan",
        order_by="EtapeParcoursRecord.ordre.asc()",
    )


class EtapeParcoursRecord(db.Model):
    """Table des étapes d'un parcours."""

    __tablename__ = "etapes_parcours"

    id = db.Column(db.Integer, primary_key=True)
    parcours_id = db.Column(db.Integer, db.ForeignKey("parcours.id"), nullable=False)
    competence_id = db.Column(
        db.Integer, db.ForeignKey("competences.id"), nullable=False
    )
    ordre = db.Column(db.Integer, nullable=False, default=1)
    validee = db.Column(db.Boolean, nullable=False, default=False)

    competence = db.relationship("CompetenceRecord", lazy=True)


class TransmissionRecord(db.Model):
    """Table des demandes/relations de mentorat (Transmission)."""

    __tablename__ = "transmissions"

    id = db.Column(db.Integer, primary_key=True)
    apprenant_id = db.Column(
        db.Integer, db.ForeignKey("utilisateurs.id"), nullable=False
    )
    mentor_id = db.Column(
        db.Integer, db.ForeignKey("utilisateurs.id"), nullable=False
    )
    competence_id = db.Column(
        db.Integer, db.ForeignKey("competences.id"), nullable=False
    )
    statut = db.Column(db.String(30), nullable=False, default="EN_ATTENTE")
    message_demande = db.Column(db.Text, nullable=False, default="")
    created_at = db.Column(db.DateTime, default=datetime.now, nullable=False)

    apprenant = db.relationship(
        "UserRecord", foreign_keys=[apprenant_id], lazy=True
    )
    mentor = db.relationship("UserRecord", foreign_keys=[mentor_id], lazy=True)
    competence = db.relationship("CompetenceRecord", lazy=True)
    sessions = db.relationship(
        "SessionRecord",
        backref="transmission",
        lazy=True,
        cascade="all, delete-orphan",
        order_by="SessionRecord.date_heure.asc()",
    )


class SessionRecord(db.Model):
    """Table des sessions de mentorat."""

    __tablename__ = "sessions"

    id = db.Column(db.Integer, primary_key=True)
    transmission_id = db.Column(
        db.Integer, db.ForeignKey("transmissions.id"), nullable=False
    )
    date_heure = db.Column(db.DateTime, nullable=False)
    duree_min = db.Column(db.Integer, nullable=False, default=60)
    type_session = db.Column(db.String(30), nullable=False, default="VISIO")
    statut = db.Column(db.String(30), nullable=False, default="EN_ATTENTE")
    notes_session = db.Column(db.Text, nullable=False, default="")

    evaluations = db.relationship(
        "EvaluationRecord",
        backref="session",
        lazy=True,
        cascade="all, delete-orphan",
    )


class EvaluationRecord(db.Model):
    """Table des évaluations de sessions."""

    __tablename__ = "evaluations"

    id = db.Column(db.Integer, primary_key=True)
    session_id = db.Column(db.Integer, db.ForeignKey("sessions.id"), nullable=False)
    auteur_id = db.Column(
        db.Integer, db.ForeignKey("utilisateurs.id"), nullable=False
    )
    note = db.Column(db.Integer, nullable=False)
    commentaire = db.Column(db.Text, nullable=False, default="")
    date = db.Column(db.DateTime, default=datetime.now, nullable=False)
    moderee = db.Column(db.Boolean, nullable=False, default=False)

    auteur = db.relationship("UserRecord", lazy=True)


class NotificationRecord(db.Model):
    """Table des notifications utilisateurs."""

    __tablename__ = "notifications"

    id = db.Column(db.Integer, primary_key=True)
    utilisateur_id = db.Column(
        db.Integer, db.ForeignKey("utilisateurs.id"), nullable=False
    )
    message = db.Column(db.Text, nullable=False)
    lue = db.Column(db.Boolean, nullable=False, default=False)
    date_creation = db.Column(db.DateTime, default=datetime.now, nullable=False)


class ModerationLogRecord(db.Model):
    """Journal des actions de modération et d'administration."""

    __tablename__ = "moderation_logs"

    id = db.Column(db.Integer, primary_key=True)
    admin_id = db.Column(
        db.Integer, db.ForeignKey("utilisateurs.id"), nullable=False
    )
    cible_type = db.Column(db.String(50), nullable=False)
    cible_id = db.Column(db.Integer, nullable=True)
    motif = db.Column(db.String(200), nullable=False)
    contenu_extrait = db.Column(db.Text, nullable=False, default="")
    created_at = db.Column(db.DateTime, default=datetime.now, nullable=False)

    admin = db.relationship("UserRecord", lazy=True)


def seed_database() -> None:
    """Initialise la base de données avec un jeu de données réaliste pour la démonstration."""
    if UserRecord.query.first() is not None:
        return

    # 1. Compétences académiques
    comps_data = [
        ("Python Avancé & POO", "PROGRAMMATION", "Classes abstraites, polymorphisme, encapsulation, design patterns."),
        ("Architecture UML", "GENIE_LOGICIEL", "Diagrammes de classes, cas d'utilisation, multiplicité et composition."),
        ("Flask & Développement Web", "GENIE_LOGICIEL", "Routes, Blueprints, Jinja2, SQLAlchemy et sécurité web."),
        ("Machine Learning", "INTELLIGENCE_ARTIFICIELLE", "Régression, classification, validation croisée avec Scikit-learn."),
        ("Deep Learning & PyTorch", "INTELLIGENCE_ARTIFICIELLE", "Réseaux de neurones, CNN, Transformers et entraînement GPU."),
        ("Data Science & Pandas", "DATA_SCIENCE", "Nettoyage, agrégation, analyse exploratoire et visualisation."),
        ("SQL & Bases de Données", "DATA_SCIENCE", "Modélisation relationnelle, jointures, indexation et SQLite/PostgreSQL."),
        ("Algorithmique & Complexité", "MATHEMATIQUES", "Structures de données, graphes, programmation dynamique."),
        ("Linux & Conteneurisation Docker", "SYSTEMES_RESEAUX", "Administration système, conteneurs et déploiement continu."),
        ("Communication & Soutenance", "SOFT_SKILLS", "Structuration d'exposé technique et défense orale de projet."),
    ]
    comp_map: dict[str, CompetenceRecord] = {}
    for nom, cat, desc in comps_data:
        c = CompetenceRecord(nom=nom, categorie=cat, description=desc)
        db.session.add(c)
        comp_map[nom] = c
    db.session.flush()

    # Prérequis
    comp_map["Flask & Développement Web"].prerequis_ids_json = json.dumps(
        [comp_map["Python Avancé & POO"].id]
    )
    comp_map["Machine Learning"].prerequis_ids_json = json.dumps(
        [comp_map["Python Avancé & POO"].id, comp_map["Data Science & Pandas"].id]
    )
    comp_map["Deep Learning & PyTorch"].prerequis_ids_json = json.dumps(
        [comp_map["Machine Learning"].id]
    )

    # 2. Utilisateurs de démonstration
    admin = UserRecord(
        nom="Pr. Manar Kassou (Admin)",
        email="admin@knowlink.ma",
        mot_de_passe_hash=generate_password_hash("Admin123!"),
        role="administrateur",
        bio="Administratrice principale de la plateforme académique KNOWLINK.",
        niveau_etude="DOCTORAT",
        filiere="Administration Système",
        niveau_acces=3,
        actions_json=json.dumps(["Initialisation de la plateforme KNOWLINK"]),
    )

    etudiant1 = UserRecord(
        nom="Youssef El Aouni",
        email="youssef@knowlink.ma",
        mot_de_passe_hash=generate_password_hash("Etudiant123!"),
        role="etudiant",
        bio="Étudiant en IA S3 passionné par l'architecture Python et le Machine Learning.",
        niveau_etude="L3",
        filiere="Intelligence Artificielle",
        objectifs_json=json.dumps([
            "Maîtriser la POO avancée en Python",
            "Construire une application Flask complète",
            "Débuter en Machine Learning",
        ]),
    )

    etudiant2 = UserRecord(
        nom="Salma Benali",
        email="salma@knowlink.ma",
        mot_de_passe_hash=generate_password_hash("Etudiant123!"),
        role="etudiant",
        bio="Étudiante en Data Science cherchant à approfondir Deep Learning et SQL.",
        niveau_etude="M1",
        filiere="Data Science",
        objectifs_json=json.dumps([
            "Approfondir Deep Learning & PyTorch",
            "Optimiser mes requêtes SQL",
        ]),
    )

    etudiant3 = UserRecord(
        nom="Omar Tazi",
        email="omar@knowlink.ma",
        mot_de_passe_hash=generate_password_hash("Etudiant123!"),
        role="etudiant",
        bio="Étudiant en Génie Logiciel préparant son projet de fin d'études.",
        niveau_etude="L2",
        filiere="Génie Logiciel",
        objectifs_json=json.dumps([
            "Concevoir des diagrammes UML rigoureux",
            "Déployer avec Docker",
        ]),
    )

    mentor1 = UserRecord(
        nom="Nadia Chraibi",
        email="nadia@knowlink.ma",
        mot_de_passe_hash=generate_password_hash("Mentor123!"),
        role="mentor",
        bio="Mentore senior en IA & Python avancé. Lauréate du hackathon national IA 2025.",
        niveau_etude="M2",
        filiere="Intelligence Artificielle",
        objectifs_json=json.dumps(["Transmettre les bonnes pratiques IA & Python"]),
        disponibilites_json=json.dumps(["Lundi 18h-20h", "Mercredi 16h-19h", "Samedi 10h-13h"]),
        note_moyenne=4.9,
        capacite_max=5,
    )

    mentor2 = UserRecord(
        nom="Karim Berrada",
        email="karim@knowlink.ma",
        mot_de_passe_hash=generate_password_hash("Mentor123!"),
        role="mentor",
        bio="Doctorant en Data Science & NLP. Accompagnement sur Pandas, ML et recherche.",
        niveau_etude="DOCTORAT",
        filiere="Data Science",
        objectifs_json=json.dumps(["Guider les étudiants sur leurs projets Data"]),
        disponibilites_json=json.dumps(["Mardi 17h-19h", "Jeudi 18h-20h"]),
        note_moyenne=4.7,
        capacite_max=4,
    )

    mentor3 = UserRecord(
        nom="Imane Fassi",
        email="imane@knowlink.ma",
        mot_de_passe_hash=generate_password_hash("Mentor123!"),
        role="mentor",
        bio="Architecte logicielle junior & mentore Flask / UML / Clean Code.",
        niveau_etude="M2",
        filiere="Génie Logiciel",
        objectifs_json=json.dumps(["Aider à structurer des applications web propres"]),
        disponibilites_json=json.dumps(["Lundi 14h-17h", "Vendredi 17h-19h"]),
        note_moyenne=4.8,
        capacite_max=6,
    )

    mentor4 = UserRecord(
        nom="Mehdi Alaoui",
        email="mehdi@knowlink.ma",
        mot_de_passe_hash=generate_password_hash("Mentor123!"),
        role="mentor",
        bio="Spécialiste Linux, Docker et architectures distribuées.",
        niveau_etude="M2",
        filiere="Systèmes & Réseaux",
        objectifs_json=json.dumps(["Démystifier DevOps et les réseaux"]),
        disponibilites_json=json.dumps(["Samedi 14h-18h"]),
        note_moyenne=4.5,
        capacite_max=4,
    )

    db.session.add_all(
        [admin, etudiant1, etudiant2, etudiant3, mentor1, mentor2, mentor3, mentor4]
    )
    db.session.flush()

    # 3. Compétences maîtrisées (Mentors & Étudiants)
    cm_list = [
        CompetenceMaitriseeRecord(utilisateur_id=mentor1.id, competence_id=comp_map["Python Avancé & POO"].id, niveau="EXPERT", validee=True),
        CompetenceMaitriseeRecord(utilisateur_id=mentor1.id, competence_id=comp_map["Machine Learning"].id, niveau="EXPERT", validee=True),
        CompetenceMaitriseeRecord(utilisateur_id=mentor1.id, competence_id=comp_map["Deep Learning & PyTorch"].id, niveau="AVANCE", validee=True),
        CompetenceMaitriseeRecord(utilisateur_id=mentor2.id, competence_id=comp_map["Data Science & Pandas"].id, niveau="EXPERT", validee=True),
        CompetenceMaitriseeRecord(utilisateur_id=mentor2.id, competence_id=comp_map["Machine Learning"].id, niveau="AVANCE", validee=True),
        CompetenceMaitriseeRecord(utilisateur_id=mentor2.id, competence_id=comp_map["SQL & Bases de Données"].id, niveau="AVANCE", validee=True),
        CompetenceMaitriseeRecord(utilisateur_id=mentor3.id, competence_id=comp_map["Flask & Développement Web"].id, niveau="EXPERT", validee=True),
        CompetenceMaitriseeRecord(utilisateur_id=mentor3.id, competence_id=comp_map["Architecture UML"].id, niveau="EXPERT", validee=True),
        CompetenceMaitriseeRecord(utilisateur_id=mentor3.id, competence_id=comp_map["Python Avancé & POO"].id, niveau="AVANCE", validee=True),
        CompetenceMaitriseeRecord(utilisateur_id=mentor4.id, competence_id=comp_map["Linux & Conteneurisation Docker"].id, niveau="EXPERT", validee=True),
        CompetenceMaitriseeRecord(utilisateur_id=mentor4.id, competence_id=comp_map["SQL & Bases de Données"].id, niveau="INTERMEDIAIRE", validee=False),
        # Étudiant 1 : quelques compétences + 1 en attente de validation admin
        CompetenceMaitriseeRecord(utilisateur_id=etudiant1.id, competence_id=comp_map["Python Avancé & POO"].id, niveau="INTERMEDIAIRE", validee=True),
        CompetenceMaitriseeRecord(utilisateur_id=etudiant1.id, competence_id=comp_map["Architecture UML"].id, niveau="DEBUTANT", validee=False),
        CompetenceMaitriseeRecord(utilisateur_id=etudiant2.id, competence_id=comp_map["Data Science & Pandas"].id, niveau="AVANCE", validee=True),
    ]
    db.session.add_all(cm_list)

    # 4. Parcours d'apprentissage
    p1 = ParcoursRecord(etudiant_id=etudiant1.id, titre="Parcours Architecte Python & IA", statut="EN_COURS")
    db.session.add(p1)
    db.session.flush()
    db.session.add_all([
        EtapeParcoursRecord(parcours_id=p1.id, competence_id=comp_map["Python Avancé & POO"].id, ordre=1, validee=True),
        EtapeParcoursRecord(parcours_id=p1.id, competence_id=comp_map["Architecture UML"].id, ordre=2, validee=True),
        EtapeParcoursRecord(parcours_id=p1.id, competence_id=comp_map["Flask & Développement Web"].id, ordre=3, validee=False),
        EtapeParcoursRecord(parcours_id=p1.id, competence_id=comp_map["Machine Learning"].id, ordre=4, validee=False),
    ])

    p2 = ParcoursRecord(etudiant_id=etudiant2.id, titre="Spécialisation Deep Learning", statut="EN_COURS")
    db.session.add(p2)
    db.session.flush()
    db.session.add_all([
        EtapeParcoursRecord(parcours_id=p2.id, competence_id=comp_map["Data Science & Pandas"].id, ordre=1, validee=True),
        EtapeParcoursRecord(parcours_id=p2.id, competence_id=comp_map["Deep Learning & PyTorch"].id, ordre=2, validee=False),
    ])

    # 5. Transmissions, Sessions & Évaluations
    t1 = TransmissionRecord(
        apprenant_id=etudiant1.id,
        mentor_id=mentor1.id,
        competence_id=comp_map["Machine Learning"].id,
        statut="ACCEPTEE",
        message_demande="Bonjour Nadia, je souhaite structurer mon premier pipeline Scikit-learn.",
    )
    t2 = TransmissionRecord(
        apprenant_id=etudiant1.id,
        mentor_id=mentor3.id,
        competence_id=comp_map["Flask & Développement Web"].id,
        statut="EN_ATTENTE",
        message_demande="Bonjour Imane, j'aimerais une revue de mon architecture Flask + Blueprints.",
    )
    t3 = TransmissionRecord(
        apprenant_id=etudiant2.id,
        mentor_id=mentor1.id,
        competence_id=comp_map["Deep Learning & PyTorch"].id,
        statut="ACCEPTEE",
        message_demande="Accompagnement sur l'entraînement d'un modèle CNN avec PyTorch.",
    )
    t4 = TransmissionRecord(
        apprenant_id=etudiant3.id,
        mentor_id=mentor3.id,
        competence_id=comp_map["Architecture UML"].id,
        statut="ACCEPTEE",
        message_demande="Besoin d'aide pour valider mon diagramme de classes UML.",
    )
    db.session.add_all([t1, t2, t3, t4])
    db.session.flush()

    now = datetime.now()
    s1 = SessionRecord(
        transmission_id=t1.id,
        date_heure=now - timedelta(days=3),
        duree_min=60,
        type_session="VISIO",
        statut="TERMINE",
        notes_session="Introduction à la validation croisée et aux pipelines.",
    )
    s2 = SessionRecord(
        transmission_id=t1.id,
        date_heure=now + timedelta(days=2, hours=2),
        duree_min=60,
        type_session="REVUE_CODE",
        statut="EN_ATTENTE",
        notes_session="Revue de code du modèle de recommandation.",
    )
    s3 = SessionRecord(
        transmission_id=t3.id,
        date_heure=now - timedelta(days=1),
        duree_min=90,
        type_session="ATELIER",
        statut="TERMINE",
        notes_session="Atelier pratique PyTorch DataLoader.",
    )
    s4 = SessionRecord(
        transmission_id=t4.id,
        date_heure=now - timedelta(days=2),
        duree_min=45,
        type_session="VISIO",
        statut="TERMINE",
        notes_session="Revue des relations de composition et d'héritage UML.",
    )
    db.session.add_all([s1, s2, s3, s4])
    db.session.flush()

    ev1 = EvaluationRecord(
        session_id=s1.id,
        auteur_id=etudiant1.id,
        note=5,
        commentaire="Excellente pédagogie, exemples très clairs sur Scikit-learn !",
    )
    ev2 = EvaluationRecord(
        session_id=s3.id,
        auteur_id=etudiant2.id,
        note=5,
        commentaire="Session très enrichissante, j'ai enfin compris les tenseurs PyTorch.",
    )
    ev3 = EvaluationRecord(
        session_id=s4.id,
        auteur_id=etudiant3.id,
        note=5,
        commentaire="Imane explique les diagrammes UML avec une grande rigueur.",
    )
    db.session.add_all([ev1, ev2, ev3])

    # 6. Notifications initiales
    db.session.add_all([
        NotificationRecord(
            utilisateur_id=etudiant1.id,
            message="Bienvenue sur KNOWLINK ! Nadia Chraibi a accepté votre demande en Machine Learning.",
            lue=False,
        ),
        NotificationRecord(
            utilisateur_id=etudiant1.id,
            message="Une session de revue de code est planifiée dans 2 jours avec Nadia Chraibi.",
            lue=False,
        ),
        NotificationRecord(
            utilisateur_id=mentor3.id,
            message="Nouvelle demande de mentorat reçue de Youssef El Aouni (Flask & Développement Web).",
            lue=False,
        ),
        NotificationRecord(
            utilisateur_id=admin.id,
            message="2 compétences maîtrisées sont en attente de validation administrative.",
            lue=False,
        ),
    ])

    db.session.commit()
