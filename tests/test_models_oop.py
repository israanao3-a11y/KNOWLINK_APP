from datetime import datetime, timedelta
import pytest

from app.models import (
    Administrateur,
    AuthorizationError,
    CapaciteMentorAtteinteError,
    Categorie,
    Competence,
    CompetenceMaitrisee,
    EtapeParcours,
    Etudiant,
    Evaluation,
    Mentor,
    MoteurRecommandation,
    Niveau,
    NiveauEtude,
    NoteInvalideError,
    Notification,
    Parcours,
    ParcoursInvalideError,
    Session,
    Statut,
    TransitionStatutInvalideError,
    Transmission,
    TypeSession,
    Utilisateur,
    ValidationError,
)


def test_abstract_classes_cannot_be_instantiated():
    with pytest.raises(TypeError):
        Utilisateur(1, "Test", "test@knowlink.ma", "secret123")  # type: ignore[abstract]
    with pytest.raises(TypeError):
        MoteurRecommandation(mentors=[], top_n=3)  # type: ignore[abstract]


def test_inheritance_and_polymorphism_roles():
    etu = Etudiant(1, "Youssef", "youssef@knowlink.ma", "pass123", NiveauEtude.L3, "IA")
    men = Mentor(2, "Nadia", "nadia@knowlink.ma", "pass123", NiveauEtude.M2, "IA")
    adm = Administrateur(3, "Manar", "admin@knowlink.ma", "pass123", niveau_acces=3)

    assert isinstance(etu, Utilisateur)
    assert isinstance(men, Etudiant)
    assert isinstance(men, Utilisateur)
    assert isinstance(adm, Utilisateur)

    assert [u.get_role() for u in (etu, men, adm)] == [
        "etudiant",
        "mentor",
        "administrateur",
    ]
    assert etu.se_connecter("pass123") is True
    assert etu.se_connecter("wrong") is False
    assert "pass123" not in etu.mot_de_passe_hash


def test_competence_eq_and_prerequis():
    c1 = Competence(1, "Python Avancé", Categorie.PROGRAMMATION)
    c2 = Competence(1, "Python Avancé", Categorie.PROGRAMMATION)
    c3 = Competence(2, "Flask", Categorie.GENIE_LOGICIEL, prerequis_list=[c1])

    assert c1 == c2
    assert c1 != c3
    assert c1 in c3.prerequis()


def test_competence_maitrisee_validation_and_level_up():
    c = Competence(1, "Machine Learning", Categorie.INTELLIGENCE_ARTIFICIELLE)
    cm = CompetenceMaitrisee(competence=c, niveau=Niveau.DEBUTANT)
    adm = Administrateur(10, "Admin", "adm@knowlink.ma", "pass123")

    assert cm.validee is False
    adm.valider_competence(cm)
    assert cm.validee is True
    assert len(adm.actions) == 1

    assert cm.monter_niveau() == Niveau.INTERMEDIAIRE
    assert cm.monter_niveau() == Niveau.AVANCE
    assert cm.monter_niveau() == Niveau.EXPERT
    with pytest.raises(ValidationError):
        cm.monter_niveau()


def test_parcours_etapes_progression_and_multiplicity():
    c1 = Competence(1, "Python", Categorie.PROGRAMMATION)
    c2 = Competence(2, "UML", Categorie.GENIE_LOGICIEL)
    etu = Etudiant(1, "Salma", "salma@knowlink.ma", "pass123")

    p_vide = Parcours(id=1, titre="Vide")
    with pytest.raises(ParcoursInvalideError):
        p_vide.verifier_multiplicite()

    e1 = EtapeParcours(1, c1)
    e2 = EtapeParcours(2, c2)
    parcours = etu.creer_parcours("Parcours IA", etapes=[e1], parcours_id=10)
    parcours.ajouter_etape(e2)
    assert parcours.progression() == 0.0

    e1.valider()
    assert e1.est_atteinte() is True
    assert parcours.progression() == 50.0

    e2.valider()
    parcours._actualiser_statut()
    assert parcours.progression() == 100.0
    assert parcours.statut == Statut.TERMINE


def test_transmission_session_evaluation_workflow():
    etu = Etudiant(1, "Omar", "omar@knowlink.ma", "pass123")
    men = Mentor(2, "Imane", "imane@knowlink.ma", "pass123", capacite_max=1)
    comp = Competence(1, "Flask", Categorie.GENIE_LOGICIEL)

    tr = Transmission(apprenant=etu, mentor=men, competence=comp)
    men.accepter_demande(tr)
    assert tr.statut == Statut.ACCEPTEE

    # Capacité max atteinte
    tr2 = Transmission(apprenant=etu, mentor=men, competence=comp)
    with pytest.raises(CapaciteMentorAtteinteError):
        men.accepter_demande(tr2)

    sess = tr.planifier_session(datetime.now() + timedelta(days=1), 60, TypeSession.VISIO)
    with pytest.raises(AuthorizationError):
        etu.evaluer(sess, 5, "Trop tôt")

    with pytest.raises(TransitionStatutInvalideError):
        sess.terminer()

    men.animer_session(sess)
    assert sess.statut == Statut.EN_COURS
    sess.terminer()
    assert sess.statut == Statut.TERMINE

    ev = etu.evaluer(sess, 5, "Super séance !")
    assert ev.note == 5
    assert men.recalculer_note_moyenne([ev]) == 5.0

    with pytest.raises(NoteInvalideError):
        Evaluation(note=6, commentaire="Invalide")


def test_notification_encapsulation_and_send():
    etu = Etudiant(1, "Youssef", "youssef@knowlink.ma", "pass123")
    notif = Notification(id=1, message="Nouvelle session")
    assert notif.lue is False
    notif.envoyer(etu)
    assert len(etu.notifications) == 1
    notif.marquer_lue()
    assert notif.lue is True
