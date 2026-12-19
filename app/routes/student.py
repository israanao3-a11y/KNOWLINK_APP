from __future__ import annotations

import json

from flask import Blueprint, flash, g, redirect, render_template, request, url_for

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
)
from app.models import KnowlinkError, Niveau, NiveauEtude
from app.security import role_required
from app.services import KnowlinkService

student_bp = Blueprint("student", __name__, url_prefix="/etudiant")


@student_bp.route("/dashboard")
@role_required("etudiant")
def dashboard():
    parcours_recs = ParcoursRecord.query.filter_by(etudiant_id=g.user.id).all()
    parcours_data = []
    for p in parcours_recs:
        total = len(p.etapes)
        done = sum(1 for e in p.etapes if e.validee)
        pct = round((done / total) * 100, 1) if total else 0.0
        parcours_data.append({"record": p, "done": done, "total": total, "pct": pct})

    avg_progress = (
        round(sum(item["pct"] for item in parcours_data) / len(parcours_data), 1)
        if parcours_data
        else 0.0
    )

    recommandations = KnowlinkService.recommander_mentors(
        g.user.id, strategie="competences", top_n=3
    )

    sessions_a_venir = (
        db.session.query(SessionRecord)
        .join(TransmissionRecord)
        .filter(
            TransmissionRecord.apprenant_id == g.user.id,
            SessionRecord.statut.in_(["EN_ATTENTE", "EN_COURS"]),
        )
        .order_by(SessionRecord.date_heure.asc())
        .limit(4)
        .all()
    )

    notifications = (
        NotificationRecord.query.filter_by(utilisateur_id=g.user.id)
        .order_by(NotificationRecord.date_creation.desc())
        .limit(5)
        .all()
    )
    competences_count = CompetenceMaitriseeRecord.query.filter_by(
        utilisateur_id=g.user.id
    ).count()

    return render_template(
        "student/dashboard.html",
        parcours_data=parcours_data,
        avg_progress=avg_progress,
        recommandations=recommandations,
        sessions_a_venir=sessions_a_venir,
        notifications=notifications,
        competences_count=competences_count,
    )


@student_bp.route("/profil", methods=["GET", "POST"])
@role_required("etudiant")
def profile():
    if request.method == "POST":
        nom = request.form.get("nom", "").strip()
        filiere = request.form.get("filiere", "").strip()
        niveau_etude = request.form.get("niveau_etude", "L3")
        bio = request.form.get("bio", "").strip()
        objectifs_raw = request.form.get("objectifs", "")
        objectifs = [o.strip() for o in objectifs_raw.splitlines() if o.strip()]
        if not nom or not filiere:
            flash("Le nom et la filière sont obligatoires.", "danger")
        else:
            g.user.nom = nom
            g.user.filiere = filiere
            if niveau_etude in NiveauEtude.__members__:
                g.user.niveau_etude = niveau_etude
            g.user.bio = bio
            g.user.objectifs_json = json.dumps(objectifs)
            db.session.commit()
            flash("Profil et objectifs mis à jour avec succès.", "success")
            return redirect(url_for("student.profile"))

    objectifs = json.loads(g.user.objectifs_json or "[]")
    return render_template(
        "student/profile.html",
        niveaux=NiveauEtude,
        objectifs_text="\n".join(objectifs),
        objectifs=objectifs,
    )


@student_bp.route("/competences", methods=["GET", "POST"])
@role_required("etudiant")
def competencies():
    if request.method == "POST":
        action = request.form.get("action", "ajouter")
        try:
            if action == "monter":
                cm_id = int(request.form.get("cm_id", 0))
                KnowlinkService.monter_niveau_competence(cm_id, g.user.id)
                flash("Niveau de compétence augmenté ! En attente de re-validation.", "success")
            else:
                comp_id = int(request.form.get("competence_id", 0))
                niveau = request.form.get("niveau", "DEBUTANT")
                KnowlinkService.ajouter_competence_maitrisee(g.user.id, comp_id, niveau)
                flash("Compétence ajoutée à votre profil.", "success")
        except (KnowlinkError, ValueError) as err:
            flash(str(err), "danger")
        return redirect(url_for("student.competencies"))

    mes_competences = CompetenceMaitriseeRecord.query.filter_by(
        utilisateur_id=g.user.id
    ).all()
    toutes_competences = CompetenceRecord.query.order_by(CompetenceRecord.nom.asc()).all()
    return render_template(
        "student/competencies.html",
        mes_competences=mes_competences,
        toutes_competences=toutes_competences,
        niveaux=Niveau,
    )


@student_bp.route("/parcours", methods=["GET", "POST"])
@role_required("etudiant")
def learning_paths():
    if request.method == "POST":
        action = request.form.get("action", "creer")
        try:
            if action == "creer":
                titre = request.form.get("titre", "")
                comp_id = int(request.form.get("competence_id", 0))
                KnowlinkService.creer_parcours(g.user.id, titre, comp_id)
                flash("Nouveau parcours d'apprentissage créé.", "success")
            elif action == "ajouter_etape":
                parcours_id = int(request.form.get("parcours_id", 0))
                comp_id = int(request.form.get("competence_id", 0))
                KnowlinkService.ajouter_etape_parcours(parcours_id, g.user.id, comp_id)
                flash("Étape ajoutée au parcours.", "success")
            elif action == "valider_etape":
                etape_id = int(request.form.get("etape_id", 0))
                KnowlinkService.valider_etape_parcours(etape_id, g.user.id)
                flash("Étape validée ! Votre progression a été recalculée.", "success")
        except (KnowlinkError, ValueError) as err:
            flash(str(err), "danger")
        return redirect(url_for("student.learning_paths"))

    parcours_recs = ParcoursRecord.query.filter_by(etudiant_id=g.user.id).all()
    parcours_list = []
    for p in parcours_recs:
        total = len(p.etapes)
        done = sum(1 for e in p.etapes if e.validee)
        pct = round((done / total) * 100, 1) if total else 0.0
        parcours_list.append({"record": p, "done": done, "total": total, "pct": pct})

    competences = CompetenceRecord.query.order_by(CompetenceRecord.nom.asc()).all()
    return render_template(
        "student/learning_paths.html",
        parcours_list=parcours_list,
        competences=competences,
    )


@student_bp.route("/mentors")
@role_required("etudiant")
def discover_mentors():
    filtre_comp = request.args.get("competence", "").strip()
    mentors_recs = UserRecord.query.filter_by(role="mentor", actif=True).all()
    mentors_data = []
    for m in mentors_recs:
        comps = [cm.competence.nom for cm in m.competences_maitrisees]
        if filtre_comp and not any(filtre_comp.lower() in c.lower() for c in comps):
            continue
        actifs = TransmissionRecord.query.filter_by(mentor_id=m.id, statut="ACCEPTEE").count()
        mentors_data.append({
            "record": m,
            "disponibilites": json.loads(m.disponibilites_json or "[]"),
            "actifs": actifs,
        })
    competences = CompetenceRecord.query.order_by(CompetenceRecord.nom.asc()).all()
    return render_template(
        "student/discover_mentors.html",
        mentors_data=mentors_data,
        competences=competences,
        filtre_comp=filtre_comp,
    )


@student_bp.route("/demandes", methods=["GET", "POST"])
@role_required("etudiant")
def requests_list():
    if request.method == "POST":
        try:
            mentor_id = int(request.form.get("mentor_id", 0))
            competence_id = int(request.form.get("competence_id", 0))
            message = request.form.get("message", "")
            KnowlinkService.envoyer_demande_mentorat(
                g.user.id, mentor_id, competence_id, message
            )
            flash("Demande de mentorat envoyée avec succès.", "success")
        except (KnowlinkError, ValueError) as err:
            flash(str(err), "danger")
        return redirect(url_for("student.requests_list"))

    demandes = (
        TransmissionRecord.query.filter_by(apprenant_id=g.user.id)
        .order_by(TransmissionRecord.created_at.desc())
        .all()
    )
    mentors = UserRecord.query.filter_by(role="mentor", actif=True).all()
    competences = CompetenceRecord.query.order_by(CompetenceRecord.nom.asc()).all()
    return render_template(
        "student/requests.html",
        demandes=demandes,
        mentors=mentors,
        competences=competences,
    )


@student_bp.route("/sessions")
@role_required("etudiant")
def sessions():
    sessions_list = (
        db.session.query(SessionRecord)
        .join(TransmissionRecord)
        .filter(TransmissionRecord.apprenant_id == g.user.id)
        .order_by(SessionRecord.date_heure.desc())
        .all()
    )
    return render_template("student/sessions.html", sessions_list=sessions_list)


@student_bp.route("/evaluations", methods=["GET", "POST"])
@role_required("etudiant")
def evaluations():
    if request.method == "POST":
        try:
            session_id = int(request.form.get("session_id", 0))
            note = int(request.form.get("note", 0))
            commentaire = request.form.get("commentaire", "")
            KnowlinkService.evaluer_session(session_id, g.user.id, note, commentaire)
            flash("Merci ! Votre évaluation a été enregistrée.", "success")
        except (KnowlinkError, ValueError) as err:
            flash(str(err), "danger")
        return redirect(url_for("student.evaluations"))

    sessions_terminees = (
        db.session.query(SessionRecord)
        .join(TransmissionRecord)
        .filter(
            TransmissionRecord.apprenant_id == g.user.id,
            SessionRecord.statut == "TERMINE",
        )
        .order_by(SessionRecord.date_heure.desc())
        .all()
    )
    a_evaluer = [
        s for s in sessions_terminees
        if not any(ev.auteur_id == g.user.id for ev in s.evaluations)
    ]
    mes_evaluations = (
        EvaluationRecord.query.filter_by(auteur_id=g.user.id)
        .order_by(EvaluationRecord.date.desc())
        .all()
    )
    return render_template(
        "student/evaluations.html",
        a_evaluer=a_evaluer,
        mes_evaluations=mes_evaluations,
    )


@student_bp.route("/notifications", methods=["GET", "POST"])
@role_required("etudiant")
def notifications():
    if request.method == "POST":
        action = request.form.get("action", "lire_une")
        if action == "tout_lire":
            KnowlinkService.marquer_toutes_notifications_lues(g.user.id)
            flash("Toutes les notifications ont été marquées comme lues.", "info")
        else:
            notif_id = int(request.form.get("notification_id", 0))
            KnowlinkService.marquer_notification_lue(notif_id, g.user.id)
        return redirect(url_for("student.notifications"))

    notifs = (
        NotificationRecord.query.filter_by(utilisateur_id=g.user.id)
        .order_by(NotificationRecord.date_creation.desc())
        .all()
    )
    return render_template("student/notifications.html", notifications=notifs)
