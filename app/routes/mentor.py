from __future__ import annotations

import json
from datetime import datetime

from flask import Blueprint, flash, g, redirect, render_template, request, url_for

from app.database import (
    CompetenceMaitriseeRecord,
    CompetenceRecord,
    EvaluationRecord,
    NotificationRecord,
    SessionRecord,
    TransmissionRecord,
    db,
)
from app.models import KnowlinkError, Niveau, NiveauEtude, TypeSession
from app.security import role_required
from app.services import KnowlinkService

mentor_bp = Blueprint("mentor", __name__, url_prefix="/mentor")


@mentor_bp.route("/dashboard")
@role_required("mentor")
def dashboard():
    apprenants_actifs = TransmissionRecord.query.filter_by(
        mentor_id=g.user.id, statut="ACCEPTEE"
    ).count()
    demandes_attente = TransmissionRecord.query.filter_by(
        mentor_id=g.user.id, statut="EN_ATTENTE"
    ).all()
    sessions_a_venir = (
        db.session.query(SessionRecord)
        .join(TransmissionRecord)
        .filter(
            TransmissionRecord.mentor_id == g.user.id,
            SessionRecord.statut.in_(["EN_ATTENTE", "EN_COURS"]),
        )
        .order_by(SessionRecord.date_heure.asc())
        .limit(5)
        .all()
    )
    competences_count = CompetenceMaitriseeRecord.query.filter_by(
        utilisateur_id=g.user.id
    ).count()
    evals_count = (
        db.session.query(EvaluationRecord)
        .join(SessionRecord)
        .join(TransmissionRecord)
        .filter(TransmissionRecord.mentor_id == g.user.id, EvaluationRecord.moderee.is_(False))
        .count()
    )
    notifications = (
        NotificationRecord.query.filter_by(utilisateur_id=g.user.id)
        .order_by(NotificationRecord.date_creation.desc())
        .limit(5)
        .all()
    )
    return render_template(
        "mentor/dashboard.html",
        apprenants_actifs=apprenants_actifs,
        demandes_attente=demandes_attente,
        sessions_a_venir=sessions_a_venir,
        competences_count=competences_count,
        evals_count=evals_count,
        notifications=notifications,
    )


@mentor_bp.route("/profil", methods=["GET", "POST"])
@role_required("mentor")
def profile():
    if request.method == "POST":
        nom = request.form.get("nom", "").strip()
        filiere = request.form.get("filiere", "").strip()
        niveau_etude = request.form.get("niveau_etude", "M2")
        bio = request.form.get("bio", "").strip()
        capacite_max = request.form.get("capacite_max", "5")
        dispos_raw = request.form.get("disponibilites", "")
        dispos = [d.strip() for d in dispos_raw.splitlines() if d.strip()]
        try:
            cap = int(capacite_max)
            if not nom or cap < 1:
                raise ValueError("Nom requis et capacité >= 1.")
            g.user.nom = nom
            g.user.filiere = filiere or g.user.filiere
            if niveau_etude in NiveauEtude.__members__:
                g.user.niveau_etude = niveau_etude
            g.user.bio = bio
            g.user.capacite_max = cap
            g.user.disponibilites_json = json.dumps(dispos)
            db.session.commit()
            flash("Profil mentor et disponibilités mis à jour.", "success")
            return redirect(url_for("mentor.profile"))
        except ValueError as err:
            flash(str(err), "danger")

    dispos = json.loads(g.user.disponibilites_json or "[]")
    return render_template(
        "mentor/profile.html",
        niveaux=NiveauEtude,
        dispos_text="\n".join(dispos),
        disponibilites=dispos,
    )


@mentor_bp.route("/competences", methods=["GET", "POST"])
@role_required("mentor")
def competencies():
    if request.method == "POST":
        action = request.form.get("action", "ajouter")
        try:
            if action == "monter":
                cm_id = int(request.form.get("cm_id", 0))
                KnowlinkService.monter_niveau_competence(cm_id, g.user.id)
                flash("Niveau de compétence mis à jour.", "success")
            else:
                comp_id = int(request.form.get("competence_id", 0))
                niveau = request.form.get("niveau", "AVANCE")
                KnowlinkService.ajouter_competence_maitrisee(g.user.id, comp_id, niveau)
                flash("Compétence ajoutée à votre profil mentor.", "success")
        except (KnowlinkError, ValueError) as err:
            flash(str(err), "danger")
        return redirect(url_for("mentor.competencies"))

    mes_competences = CompetenceMaitriseeRecord.query.filter_by(
        utilisateur_id=g.user.id
    ).all()
    toutes_competences = CompetenceRecord.query.order_by(CompetenceRecord.nom.asc()).all()
    return render_template(
        "mentor/competencies.html",
        mes_competences=mes_competences,
        toutes_competences=toutes_competences,
        niveaux=Niveau,
    )


@mentor_bp.route("/demandes", methods=["GET", "POST"])
@role_required("mentor")
def requests_list():
    if request.method == "POST":
        try:
            t_id = int(request.form.get("transmission_id", 0))
            decision = request.form.get("decision", "accepter")
            KnowlinkService.repondre_demande_mentorat(
                t_id, g.user.id, accepter=(decision == "accepter")
            )
            flash(
                "Demande acceptée ! Vous pouvez maintenant planifier une session."
                if decision == "accepter"
                else "Demande refusée.",
                "success" if decision == "accepter" else "info",
            )
        except (KnowlinkError, ValueError) as err:
            flash(str(err), "danger")
        return redirect(url_for("mentor.requests_list"))

    demandes = (
        TransmissionRecord.query.filter_by(mentor_id=g.user.id)
        .order_by(TransmissionRecord.created_at.desc())
        .all()
    )
    return render_template("mentor/requests.html", demandes=demandes)


@mentor_bp.route("/sessions", methods=["GET", "POST"])
@role_required("mentor")
def sessions():
    if request.method == "POST":
        action = request.form.get("action", "planifier")
        try:
            if action == "planifier":
                t_id = int(request.form.get("transmission_id", 0))
                dt_str = request.form.get("date_heure", "")
                duree = int(request.form.get("duree_min", 60))
                type_s = request.form.get("type_session", "VISIO")
                notes = request.form.get("notes_session", "")
                dt = datetime.fromisoformat(dt_str)
                KnowlinkService.planifier_session(
                    t_id, g.user.id, dt, duree, type_s, notes
                )
                flash("Session planifiée et étudiant notifié.", "success")
            elif action in ("demarrer", "terminer"):
                s_id = int(request.form.get("session_id", 0))
                KnowlinkService.changer_statut_session(s_id, g.user.id, action)
                flash(
                    "Session démarrée." if action == "demarrer" else "Session terminée !",
                    "success",
                )
        except (KnowlinkError, ValueError) as err:
            flash(str(err), "danger")
        return redirect(url_for("mentor.sessions"))

    transmissions_acceptees = TransmissionRecord.query.filter_by(
        mentor_id=g.user.id, statut="ACCEPTEE"
    ).all()
    sessions_list = (
        db.session.query(SessionRecord)
        .join(TransmissionRecord)
        .filter(TransmissionRecord.mentor_id == g.user.id)
        .order_by(SessionRecord.date_heure.desc())
        .all()
    )
    return render_template(
        "mentor/sessions.html",
        transmissions_acceptees=transmissions_acceptees,
        sessions_list=sessions_list,
        types_session=TypeSession,
    )


@mentor_bp.route("/evaluations")
@role_required("mentor")
def evaluations():
    evals = (
        db.session.query(EvaluationRecord)
        .join(SessionRecord)
        .join(TransmissionRecord)
        .filter(TransmissionRecord.mentor_id == g.user.id, EvaluationRecord.moderee.is_(False))
        .order_by(EvaluationRecord.date.desc())
        .all()
    )
    distribution = {i: sum(1 for e in evals if e.note == i) for i in range(1, 6)}
    return render_template(
        "mentor/evaluations.html",
        evaluations=evals,
        distribution=distribution,
    )


@mentor_bp.route("/notifications", methods=["GET", "POST"])
@role_required("mentor")
def notifications():
    if request.method == "POST":
        action = request.form.get("action", "lire_une")
        if action == "tout_lire":
            KnowlinkService.marquer_toutes_notifications_lues(g.user.id)
            flash("Toutes les notifications ont été marquées comme lues.", "info")
        else:
            notif_id = int(request.form.get("notification_id", 0))
            KnowlinkService.marquer_notification_lue(notif_id, g.user.id)
        return redirect(url_for("mentor.notifications"))

    notifs = (
        NotificationRecord.query.filter_by(utilisateur_id=g.user.id)
        .order_by(NotificationRecord.date_creation.desc())
        .all()
    )
    return render_template("mentor/notifications.html", notifications=notifs)
