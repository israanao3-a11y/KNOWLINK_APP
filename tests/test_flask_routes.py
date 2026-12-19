import pytest

from config import TestConfig
from app import create_app
from app.database import (
    CompetenceMaitriseeRecord,
    CompetenceRecord,
    EvaluationRecord,
    NotificationRecord,
    ParcoursRecord,
    SessionRecord,
    TransmissionRecord,
    UserRecord,
    db,
    seed_database,
)


@pytest.fixture
def client():
    app = create_app(TestConfig)
    with app.app_context():
        seed_database()
        yield app.test_client()
        db.session.remove()
        db.drop_all()


def login(client, email, password):
    return client.post(
        "/auth/connexion",
        data={"email": email, "mot_de_passe": password},
        follow_redirects=True,
    )


def test_public_pages_status_200(client):
    for url in ("/", "/a-propos", "/comment-ca-marche", "/auth/inscription", "/auth/connexion"):
        resp = client.get(url)
        assert resp.status_code == 200


def test_registration_and_login_flow(client):
    resp = client.post(
        "/auth/inscription",
        data={
            "nom": "Nouvel Etudiant",
            "email": "nouveau@knowlink.ma",
            "mot_de_passe": "Secret123!",
            "role": "etudiant",
            "niveau_etude": "L3",
            "filiere": "IA",
        },
        follow_redirects=True,
    )
    assert resp.status_code == 200
    assert "Tableau de bord Étudiant" in resp.get_data(as_text=True)

    user = UserRecord.query.filter_by(email="nouveau@knowlink.ma").first()
    assert user is not None
    assert user.mot_de_passe_hash != "Secret123!"


def test_rbac_authorization(client):
    # Sans connexion -> redirection vers /auth/connexion
    resp = client.get("/etudiant/dashboard", follow_redirects=False)
    assert resp.status_code == 302

    # Étudiant ne peut pas accéder au dashboard mentor ou admin
    login(client, "youssef@knowlink.ma", "Etudiant123!")
    resp_mentor = client.get("/mentor/dashboard", follow_redirects=True)
    assert "Accès refusé" in resp_mentor.get_data(as_text=True)
    resp_admin = client.get("/admin/dashboard", follow_redirects=True)
    assert "Accès refusé" in resp_admin.get_data(as_text=True)


def test_student_learning_path_recommendations_and_notifications(client):
    login(client, "youssef@knowlink.ma", "Etudiant123!")

    comp = CompetenceRecord.query.first()
    resp = client.post(
        "/etudiant/parcours",
        data={"action": "creer", "titre": "Parcours Test", "competence_id": comp.id},
        follow_redirects=True,
    )
    assert resp.status_code == 200
    assert ParcoursRecord.query.filter_by(titre="Parcours Test").first() is not None

    # Test recommandations IA (compétences & réputation)
    assert client.get("/recommandations/?strategie=competences").status_code == 200
    assert client.get("/recommandations/?strategie=reputation").status_code == 200

    # Marquer notifications comme lues
    etu = UserRecord.query.filter_by(email="youssef@knowlink.ma").first()
    client.post("/etudiant/notifications", data={"action": "tout_lire"}, follow_redirects=True)
    assert NotificationRecord.query.filter_by(utilisateur_id=etu.id, lue=False).count() == 0


def test_mentor_and_admin_workflows(client):
    # 1. Mentor accepte la demande en attente et planifie + anime + termine une session
    login(client, "imane@knowlink.ma", "Mentor123!")
    imane = UserRecord.query.filter_by(email="imane@knowlink.ma").first()
    demande = TransmissionRecord.query.filter_by(mentor_id=imane.id, statut="EN_ATTENTE").first()
    assert demande is not None

    client.post(
        "/mentor/demandes",
        data={"transmission_id": demande.id, "decision": "accepter"},
        follow_redirects=True,
    )
    db.session.refresh(demande)
    assert demande.statut == "ACCEPTEE"

    client.post(
        "/mentor/sessions",
        data={
            "action": "planifier",
            "transmission_id": demande.id,
            "date_heure": "2026-12-25T15:00",
            "duree_min": "60",
            "type_session": "VISIO",
            "notes_session": "Revue Flask",
        },
        follow_redirects=True,
    )
    sess = SessionRecord.query.filter_by(transmission_id=demande.id).first()
    assert sess is not None

    client.post("/mentor/sessions", data={"action": "demarrer", "session_id": sess.id}, follow_redirects=True)
    client.post("/mentor/sessions", data={"action": "terminer", "session_id": sess.id}, follow_redirects=True)
    db.session.refresh(sess)
    assert sess.statut == "TERMINE"

    # 2. Admin valide une compétence en attente et modère une évaluation
    client.post("/auth/deconnexion", follow_redirects=True)
    login(client, "admin@knowlink.ma", "Admin123!")
    cm_pending = CompetenceMaitriseeRecord.query.filter_by(validee=False).first()
    assert cm_pending is not None
    client.post(
        "/admin/validation-competences",
        data={"action": "valider", "cm_id": cm_pending.id},
        follow_redirects=True,
    )
    db.session.refresh(cm_pending)
    assert cm_pending.validee is True

    ev = EvaluationRecord.query.first()
    client.post(
        "/admin/moderation",
        data={"evaluation_id": ev.id, "motif": "Test modération"},
        follow_redirects=True,
    )
    db.session.refresh(ev)
    assert ev.moderee is True
