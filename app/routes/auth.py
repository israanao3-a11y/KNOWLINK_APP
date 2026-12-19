from __future__ import annotations

from flask import Blueprint, flash, g, redirect, render_template, request, session, url_for

from app.models import AuthenticationError, NiveauEtude, ValidationError
from app.services import KnowlinkService

auth_bp = Blueprint("auth", __name__, url_prefix="/auth")


@auth_bp.route("/inscription", methods=["GET", "POST"])
def register():
    if g.user is not None:
        return redirect(url_for("public.redirect_dashboard"))

    if request.method == "POST":
        nom = request.form.get("nom", "")
        email = request.form.get("email", "")
        mot_de_passe = request.form.get("mot_de_passe", "")
        role = request.form.get("role", "etudiant")
        niveau_etude = request.form.get("niveau_etude", "L3")
        filiere = request.form.get("filiere", "Informatique & IA")
        try:
            user = KnowlinkService.inscrire_utilisateur(
                nom=nom,
                email=email,
                mot_de_passe=mot_de_passe,
                role=role,
                niveau_etude=niveau_etude,
                filiere=filiere,
            )
            session.clear()
            session["user_id"] = user.id
            flash(f"Compte créé avec succès ! Bienvenue sur KNOWLINK, {user.nom}.", "success")
            return redirect(url_for("public.redirect_dashboard"))
        except ValidationError as err:
            flash(str(err), "danger")

    return render_template("public/register.html", niveaux=NiveauEtude)


@auth_bp.route("/connexion", methods=["GET", "POST"])
def login():
    if g.user is not None:
        return redirect(url_for("public.redirect_dashboard"))

    if request.method == "POST":
        email = request.form.get("email", "")
        mot_de_passe = request.form.get("mot_de_passe", "")
        try:
            user = KnowlinkService.authentifier(email=email, mot_de_passe=mot_de_passe)
            session.clear()
            session["user_id"] = user.id
            flash(f"Connexion réussie. Bon retour, {user.nom} !", "success")
            return redirect(url_for("public.redirect_dashboard"))
        except AuthenticationError as err:
            flash(str(err), "danger")

    return render_template("public/login.html")


@auth_bp.route("/deconnexion", methods=["POST"])
def logout():
    session.clear()
    flash("Vous avez été déconnecté.", "info")
    return redirect(url_for("public.landing"))
