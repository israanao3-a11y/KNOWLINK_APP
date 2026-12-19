from __future__ import annotations

import json
from datetime import date, datetime

from werkzeug.security import generate_password_hash

from app.database import (
    CompetenceMaitriseeRecord,
    CompetenceRecord,
    EtapeParcoursRecord,
    EvaluationRecord,
    ModerationLogRecord,
    NotificationRecord,
    ParcoursRecord,
    SessionRecord,
    TransmissionRecord,
    UserRecord,
    db,
)
from app.models import (
    Administrateur,
    AuthenticationError,
    AuthorizationError,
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
    Notification,
    Parcours,
    RecommandationCompetences,
    RecommandationReputation,
    Session,
    Statut,
    Transmission,
    TypeSession,
    Utilisateur,
    ValidationError,
)


class KnowlinkService:
    """
    Couche de service métier reliant la persistance SQLite/SQLAlchemy
    aux 15 classes orientées objet du diagramme UML.
    """

    # ------------------------------------------------------------------
    # Hydratation ORM -> Objets métier UML
    # ------------------------------------------------------------------
    @staticmethod
    def _to_competence(rec: CompetenceRecord) -> Competence:
        return Competence(
            id=rec.id,
            nom=rec.nom,
            categorie=Categorie[rec.categorie] if rec.categorie in Categorie.__members__ else Categorie.AUTRE,
        )

    @classmethod
    def _to_competence_maitrisee(cls, rec: CompetenceMaitriseeRecord) -> CompetenceMaitrisee:
        comp = cls._to_competence(rec.competence)
        niveau = Niveau[rec.niveau] if rec.niveau in Niveau.__members__ else Niveau.DEBUTANT
        return CompetenceMaitrisee(
            id=rec.id,
            competence=comp,
            niveau=niveau,
            validee=rec.validee,
            date_obtention=rec.date_obtention,
        )

    @classmethod
    def _to_parcours(cls, rec: ParcoursRecord) -> Parcours:
        etapes = [
            EtapeParcours(
                id=e.id,
                ordre=e.ordre,
                competence_cible=cls._to_competence(e.competence),
                validee=e.validee,
            )
            for e in rec.etapes
        ]
        statut = Statut[rec.statut] if rec.statut in Statut.__members__ else Statut.EN_COURS
        return Parcours(id=rec.id, titre=rec.titre, statut=statut, etapes=etapes)

    @classmethod
    def to_domain_user(cls, rec: UserRecord) -> Utilisateur:
        """Instancie la classe concrète appropriée (Etudiant, Mentor, Administrateur)."""
        if rec.role == "administrateur":
            return Administrateur(
                id=rec.id,
                nom=rec.nom,
                email=rec.email,
                mot_de_passe=rec.mot_de_passe_hash,
                niveau_acces=rec.niveau_acces,
                actions=json.loads(rec.actions_json or "[]"),
                already_hashed=True,
            )

        niveau_etude = (
            NiveauEtude[rec.niveau_etude]
            if rec.niveau_etude in NiveauEtude.__members__
            else NiveauEtude.L3
        )
        objectifs = json.loads(rec.objectifs_json or "[]")

        if rec.role == "mentor":
            user: Etudiant = Mentor(
                id=rec.id,
                nom=rec.nom,
                email=rec.email,
                mot_de_passe=rec.mot_de_passe_hash,
                niveau=niveau_etude,
                filiere=rec.filiere,
                objectifs=objectifs,
                disponibilites=json.loads(rec.disponibilites_json or "[]"),
                note_moyenne=rec.note_moyenne,
                capacite_max=rec.capacite_max,
                already_hashed=True,
            )
            actifs = TransmissionRecord.query.filter_by(
                mentor_id=rec.id, statut="ACCEPTEE"
            ).count()
            nb_evals = (
                db.session.query(EvaluationRecord)
                .join(SessionRecord)
                .join(TransmissionRecord)
                .filter(TransmissionRecord.mentor_id == rec.id, EvaluationRecord.moderee.is_(False))
                .count()
            )
            assert isinstance(user, Mentor)
            user.nb_apprenants_actifs = actifs
            user.nb_evaluations = nb_evals
        else:
            user = Etudiant(
                id=rec.id,
                nom=rec.nom,
                email=rec.email,
                mot_de_passe=rec.mot_de_passe_hash,
                niveau=niveau_etude,
                filiere=rec.filiere,
                objectifs=objectifs,
                already_hashed=True,
            )

        for cm_rec in rec.competences_maitrisees:
            user.ajouter_competence_maitrisee(cls._to_competence_maitrisee(cm_rec))

        for p_rec in rec.parcours:
            parcours_obj = cls._to_parcours(p_rec)
            user._parcours.append(parcours_obj)

        for n_rec in rec.notifications:
            user.ajouter_notification(
                Notification(
                    id=n_rec.id,
                    message=n_rec.message,
                    lue=n_rec.lue,
                    date_creation=n_rec.date_creation,
                )
            )
        return user

    # ------------------------------------------------------------------
    # Authentification & Inscription
    # ------------------------------------------------------------------
    @classmethod
    def inscrire_utilisateur(
        cls,
        nom: str,
        email: str,
        mot_de_passe: str,
        role: str = "etudiant",
        niveau_etude: str = "L3",
        filiere: str = "Informatique & IA",
    ) -> UserRecord:
        email_clean = (email or "").strip().lower()
        if not nom or not nom.strip():
            raise ValidationError("Le nom complet est obligatoire.")
        if "@" not in email_clean:
            raise ValidationError("Adresse email invalide.")
        if len(mot_de_passe or "") < 6:
            raise ValidationError("Le mot de passe doit contenir au moins 6 caractères.")
        if role not in ("etudiant", "mentor"):
            raise ValidationError("Le rôle doit être 'etudiant' ou 'mentor'.")
        if UserRecord.query.filter_by(email=email_clean).first():
            raise ValidationError("Un compte existe déjà avec cette adresse email.")

        # Validation via les constructeurs métier UML
        if role == "mentor":
            domain_user: Utilisateur = Mentor(
                id=0,
                nom=nom,
                email=email_clean,
                mot_de_passe=mot_de_passe,
                niveau=NiveauEtude[niveau_etude] if niveau_etude in NiveauEtude.__members__ else NiveauEtude.M1,
                filiere=filiere,
            )
        else:
            domain_user = Etudiant(
                id=0,
                nom=nom,
                email=email_clean,
                mot_de_passe=mot_de_passe,
                niveau=NiveauEtude[niveau_etude] if niveau_etude in NiveauEtude.__members__ else NiveauEtude.L3,
                filiere=filiere,
            )

        rec = UserRecord(
            nom=domain_user.nom,
            email=domain_user.email,
            mot_de_passe_hash=domain_user.mot_de_passe_hash,
            role=domain_user.get_role(),
            niveau_etude=niveau_etude if niveau_etude in NiveauEtude.__members__ else "L3",
            filiere=filiere.strip() or "Informatique & IA",
        )
        db.session.add(rec)
        db.session.flush()

        cls.notifier(
            rec.id,
            f"Bienvenue sur KNOWLINK, {rec.nom} ! Complétez votre profil et vos objectifs pour démarrer.",
        )
        db.session.commit()
        return rec

    @classmethod
    def authentifier(cls, email: str, mot_de_passe: str) -> UserRecord:
        email_clean = (email or "").strip().lower()
        rec = UserRecord.query.filter_by(email=email_clean).first()
        if not rec:
            raise AuthenticationError("Identifiants incorrects.")
        if not rec.actif:
            raise AuthenticationError("Ce compte a été désactivé par un administrateur.")
        domain_user = cls.to_domain_user(rec)
        if not domain_user.se_connecter(mot_de_passe):
            raise AuthenticationError("Identifiants incorrects.")
        return rec

    # ------------------------------------------------------------------
    # Notifications
    # ------------------------------------------------------------------
    @staticmethod
    def notifier(utilisateur_id: int, message: str) -> NotificationRecord:
        notif_domain = Notification(id=0, message=message)
        rec = NotificationRecord(
            utilisateur_id=utilisateur_id,
            message=notif_domain.message,
            lue=False,
        )
        db.session.add(rec)
        return rec

    @staticmethod
    def marquer_notification_lue(notification_id: int, utilisateur_id: int) -> None:
        rec = NotificationRecord.query.filter_by(
            id=notification_id, utilisateur_id=utilisateur_id
        ).first()
        if rec:
            n = Notification(id=rec.id, message=rec.message, lue=rec.lue)
            n.marquer_lue()
            rec.lue = n.lue
            db.session.commit()

    @staticmethod
    def marquer_toutes_notifications_lues(utilisateur_id: int) -> None:
        NotificationRecord.query.filter_by(
            utilisateur_id=utilisateur_id, lue=False
        ).update({"lue": True})
        db.session.commit()

    # ------------------------------------------------------------------
    # Parcours & Étapes
    # ------------------------------------------------------------------
    @classmethod
    def creer_parcours(
        cls, etudiant_id: int, titre: str, competence_id: int
    ) -> ParcoursRecord:
        user_rec = db.session.get(UserRecord, etudiant_id)
        comp_rec = db.session.get(CompetenceRecord, competence_id)
        if not user_rec or not comp_rec:
            raise ValidationError("Étudiant ou compétence introuvable.")

        etudiant_domain = cls.to_domain_user(user_rec)
        if not isinstance(etudiant_domain, Etudiant):
            raise AuthorizationError("Seuls les étudiants/mentors peuvent créer un parcours.")

        comp_domain = cls._to_competence(comp_rec)
        premiere_etape = EtapeParcours(ordre=1, competence_cible=comp_domain)
        parcours_domain = etudiant_domain.creer_parcours(titre=titre, etapes=[premiere_etape])
        parcours_domain.verifier_multiplicite()

        p_rec = ParcoursRecord(
            etudiant_id=etudiant_id,
            titre=parcours_domain.titre,
            statut=parcours_domain.statut.name,
        )
        db.session.add(p_rec)
        db.session.flush()

        e_rec = EtapeParcoursRecord(
            parcours_id=p_rec.id,
            competence_id=comp_rec.id,
            ordre=1,
            validee=False,
        )
        db.session.add(e_rec)
        db.session.commit()
        return p_rec

    @classmethod
    def ajouter_etape_parcours(
        cls, parcours_id: int, etudiant_id: int, competence_id: int
    ) -> EtapeParcoursRecord:
        p_rec = ParcoursRecord.query.filter_by(
            id=parcours_id, etudiant_id=etudiant_id
        ).first()
        comp_rec = db.session.get(CompetenceRecord, competence_id)
        if not p_rec or not comp_rec:
            raise ValidationError("Parcours ou compétence introuvable.")

        parcours_domain = cls._to_parcours(p_rec)
        nouvel_ordre = len(parcours_domain.etapes) + 1
        etape = EtapeParcours(ordre=nouvel_ordre, competence_cible=cls._to_competence(comp_rec))
        parcours_domain.ajouter_etape(etape)

        e_rec = EtapeParcoursRecord(
            parcours_id=p_rec.id,
            competence_id=comp_rec.id,
            ordre=etape.ordre,
            validee=False,
        )
        p_rec.statut = parcours_domain.statut.name
        db.session.add(e_rec)
        db.session.commit()
        return e_rec

    @classmethod
    def valider_etape_parcours(cls, etape_id: int, etudiant_id: int) -> None:
        e_rec = db.session.get(EtapeParcoursRecord, etape_id)
        if not e_rec or e_rec.parcours.etudiant_id != etudiant_id:
            raise AuthorizationError("Étape introuvable ou non autorisée.")

        p_rec = e_rec.parcours
        etape_domain = EtapeParcours(
            id=e_rec.id,
            ordre=e_rec.ordre,
            competence_cible=cls._to_competence(e_rec.competence),
            validee=e_rec.validee,
        )
        etape_domain.valider()
        e_rec.validee = etape_domain.validee

        parcours_domain = cls._to_parcours(p_rec)
        parcours_domain._actualiser_statut()
        p_rec.statut = parcours_domain.statut.name
        db.session.commit()

    # ------------------------------------------------------------------
    # Compétences maîtrisées
    # ------------------------------------------------------------------
    @classmethod
    def ajouter_competence_maitrisee(
        cls, utilisateur_id: int, competence_id: int, niveau_str: str
    ) -> CompetenceMaitriseeRecord:
        comp_rec = db.session.get(CompetenceRecord, competence_id)
        if not comp_rec:
            raise ValidationError("Compétence introuvable.")
        existant = CompetenceMaitriseeRecord.query.filter_by(
            utilisateur_id=utilisateur_id, competence_id=competence_id
        ).first()
        if existant:
            raise ValidationError("Cette compétence est déjà présente dans votre profil.")

        niveau = Niveau[niveau_str] if niveau_str in Niveau.__members__ else Niveau.DEBUTANT
        cm_domain = CompetenceMaitrisee(competence=cls._to_competence(comp_rec), niveau=niveau)
        rec = CompetenceMaitriseeRecord(
            utilisateur_id=utilisateur_id,
            competence_id=competence_id,
            niveau=cm_domain.niveau.name,
            validee=False,
            date_obtention=date.today(),
        )
        db.session.add(rec)
        db.session.commit()
        return rec

    @classmethod
    def monter_niveau_competence(cls, cm_id: int, utilisateur_id: int) -> None:
        rec = CompetenceMaitriseeRecord.query.filter_by(
            id=cm_id, utilisateur_id=utilisateur_id
        ).first()
        if not rec:
            raise AuthorizationError("Compétence maîtrisée introuvable.")
        cm_domain = cls._to_competence_maitrisee(rec)
        nouveau = cm_domain.monter_niveau()
        rec.niveau = nouveau.name
        rec.validee = False  # Re-validation requise après montée de niveau
        rec.date_obtention = date.today()
        db.session.commit()

    @classmethod
    def valider_competence_admin(cls, admin_id: int, cm_id: int) -> None:
        admin_rec = db.session.get(UserRecord, admin_id)
        cm_rec = db.session.get(CompetenceMaitriseeRecord, cm_id)
        if not admin_rec or admin_rec.role != "administrateur":
            raise AuthorizationError("Action réservée à un administrateur.")
        if not cm_rec:
            raise ValidationError("Compétence maîtrisée introuvable.")

        admin_domain = cls.to_domain_user(admin_rec)
        assert isinstance(admin_domain, Administrateur)
        cm_domain = cls._to_competence_maitrisee(cm_rec)
        admin_domain.valider_competence(cm_domain)

        cm_rec.validee = cm_domain.validee
        cm_rec.date_obtention = cm_domain.date_obtention
        admin_rec.actions_json = json.dumps(admin_domain.actions)
        cls.notifier(
            cm_rec.utilisateur_id,
            f"Votre compétence « {cm_rec.competence.nom} » ({cm_rec.niveau}) a été validée par l'administration.",
        )
        db.session.commit()

    # ------------------------------------------------------------------
    # Transmissions, Sessions & Évaluations
    # ------------------------------------------------------------------
    @classmethod
    def envoyer_demande_mentorat(
        cls, apprenant_id: int, mentor_id: int, competence_id: int, message: str = ""
    ) -> TransmissionRecord:
        if apprenant_id == mentor_id:
            raise ValidationError("Vous ne pouvez pas vous envoyer une demande à vous-même.")
        mentor_rec = db.session.get(UserRecord, mentor_id)
        comp_rec = db.session.get(CompetenceRecord, competence_id)
        apprenant_rec = db.session.get(UserRecord, apprenant_id)
        if not mentor_rec or mentor_rec.role != "mentor":
            raise ValidationError("Mentor introuvable.")
        if not comp_rec or not apprenant_rec:
            raise ValidationError("Compétence ou apprenant introuvable.")

        t_rec = TransmissionRecord(
            apprenant_id=apprenant_id,
            mentor_id=mentor_id,
            competence_id=competence_id,
            statut="EN_ATTENTE",
            message_demande=(message or "").strip(),
        )
        db.session.add(t_rec)
        cls.notifier(
            mentor_id,
            f"Nouvelle demande de mentorat de {apprenant_rec.nom} pour « {comp_rec.nom} ».",
        )
        db.session.commit()
        return t_rec

    @classmethod
    def repondre_demande_mentorat(
        cls, transmission_id: int, mentor_id: int, accepter: bool
    ) -> None:
        t_rec = TransmissionRecord.query.filter_by(
            id=transmission_id, mentor_id=mentor_id
        ).first()
        if not t_rec:
            raise AuthorizationError("Demande introuvable ou non autorisée.")

        mentor_domain = cls.to_domain_user(t_rec.mentor)
        apprenant_domain = cls.to_domain_user(t_rec.apprenant)
        assert isinstance(mentor_domain, Mentor)
        assert isinstance(apprenant_domain, Etudiant)

        t_domain = Transmission(
            id=t_rec.id,
            apprenant=apprenant_domain,
            mentor=mentor_domain,
            competence=cls._to_competence(t_rec.competence),
            statut=Statut[t_rec.statut],
        )

        if accepter:
            mentor_domain.accepter_demande(t_domain)
            msg = f"{mentor_domain.nom} a accepté votre demande de mentorat en « {t_rec.competence.nom} »."
        else:
            t_domain.refuser()
            msg = f"{mentor_domain.nom} n'est pas disponible pour votre demande en « {t_rec.competence.nom} »."

        t_rec.statut = t_domain.statut.name
        cls.notifier(t_rec.apprenant_id, msg)
        db.session.commit()

    @classmethod
    def planifier_session(
        cls,
        transmission_id: int,
        mentor_id: int,
        date_heure: datetime,
        duree_min: int,
        type_session_str: str,
        notes: str = "",
    ) -> SessionRecord:
        t_rec = TransmissionRecord.query.filter_by(
            id=transmission_id, mentor_id=mentor_id
        ).first()
        if not t_rec:
            raise AuthorizationError("Transmission introuvable ou non autorisée.")

        mentor_domain = cls.to_domain_user(t_rec.mentor)
        apprenant_domain = cls.to_domain_user(t_rec.apprenant)
        assert isinstance(mentor_domain, Mentor)
        assert isinstance(apprenant_domain, Etudiant)

        t_domain = Transmission(
            id=t_rec.id,
            apprenant=apprenant_domain,
            mentor=mentor_domain,
            competence=cls._to_competence(t_rec.competence),
            statut=Statut[t_rec.statut],
        )
        type_sess = (
            TypeSession[type_session_str]
            if type_session_str in TypeSession.__members__
            else TypeSession.VISIO
        )
        session_domain = t_domain.planifier_session(
            date_heure=date_heure, duree_min=duree_min, type_session=type_sess
        )

        s_rec = SessionRecord(
            transmission_id=t_rec.id,
            date_heure=session_domain.date_heure,
            duree_min=session_domain.duree_min,
            type_session=session_domain.type.name,
            statut=session_domain.statut.name,
            notes_session=(notes or "").strip(),
        )
        db.session.add(s_rec)
        cls.notifier(
            t_rec.apprenant_id,
            f"Nouvelle session ({type_sess.value}) planifiée le {date_heure.strftime('%d/%m/%Y à %H:%M')} avec {mentor_domain.nom}.",
        )
        db.session.commit()
        return s_rec

    @classmethod
    def changer_statut_session(
        cls, session_id: int, mentor_id: int, action: str
    ) -> None:
        s_rec = db.session.get(SessionRecord, session_id)
        if not s_rec or s_rec.transmission.mentor_id != mentor_id:
            raise AuthorizationError("Session introuvable ou non autorisée.")

        mentor_domain = cls.to_domain_user(s_rec.transmission.mentor)
        assert isinstance(mentor_domain, Mentor)

        s_domain = Session(
            id=s_rec.id,
            date_heure=s_rec.date_heure,
            duree_min=s_rec.duree_min,
            type=TypeSession[s_rec.type_session],
            statut=Statut[s_rec.statut],
        )
        if action == "demarrer":
            mentor_domain.animer_session(s_domain)
            cls.notifier(
                s_rec.transmission.apprenant_id,
                f"Votre session avec {mentor_domain.nom} vient de démarrer !",
            )
        elif action == "terminer":
            s_domain.terminer()
            cls.notifier(
                s_rec.transmission.apprenant_id,
                f"Votre session avec {mentor_domain.nom} est terminée. Vous pouvez désormais l'évaluer.",
            )
        else:
            raise ValidationError("Action de session inconnue.")

        s_rec.statut = s_domain.statut.name
        db.session.commit()

    @classmethod
    def evaluer_session(
        cls, session_id: int, etudiant_id: int, note: int, commentaire: str = ""
    ) -> EvaluationRecord:
        s_rec = db.session.get(SessionRecord, session_id)
        if not s_rec or s_rec.transmission.apprenant_id != etudiant_id:
            raise AuthorizationError("Session introuvable ou non autorisée.")
        if EvaluationRecord.query.filter_by(session_id=session_id, auteur_id=etudiant_id).first():
            raise ValidationError("Vous avez déjà évalué cette session.")

        etudiant_domain = cls.to_domain_user(s_rec.transmission.apprenant)
        assert isinstance(etudiant_domain, Etudiant)

        s_domain = Session(
            id=s_rec.id,
            date_heure=s_rec.date_heure,
            duree_min=s_rec.duree_min,
            type=TypeSession[s_rec.type_session],
            statut=Statut[s_rec.statut],
        )
        eval_domain = etudiant_domain.evaluer(s_domain, note=int(note), commentaire=commentaire)

        ev_rec = EvaluationRecord(
            session_id=s_rec.id,
            auteur_id=etudiant_id,
            note=eval_domain.note,
            commentaire=eval_domain.commentaire,
        )
        db.session.add(ev_rec)
        db.session.flush()

        # Recalcul de la réputation du mentor via Mentor.recalculer_note_moyenne()
        mentor_rec = s_rec.transmission.mentor
        eval_recs = (
            db.session.query(EvaluationRecord)
            .join(SessionRecord)
            .join(TransmissionRecord)
            .filter(
                TransmissionRecord.mentor_id == mentor_rec.id,
                EvaluationRecord.moderee.is_(False),
            )
            .all()
        )
        mentor_domain = cls.to_domain_user(mentor_rec)
        assert isinstance(mentor_domain, Mentor)
        evals_domain = [
            Evaluation(note=r.note, commentaire=r.commentaire, date=r.date, id=r.id)
            for r in eval_recs
        ]
        mentor_rec.note_moyenne = mentor_domain.recalculer_note_moyenne(evals_domain)

        cls.notifier(
            mentor_rec.id,
            f"{etudiant_domain.nom} a évalué votre session ({eval_domain.note}/5).",
        )
        db.session.commit()
        return ev_rec

    # ------------------------------------------------------------------
    # Moteur de Recommandation (Polymorphisme)
    # ------------------------------------------------------------------
    @classmethod
    def recommander_mentors(
        cls,
        etudiant_id: int,
        strategie: str = "competences",
        top_n: int = 6,
    ) -> list[tuple[Mentor, float, UserRecord]]:
        """
        Utilise le polymorphisme de MoteurRecommandation pour recommander des mentors
        selon la stratégie choisie ('competences' ou 'reputation').
        """
        etudiant_rec = db.session.get(UserRecord, etudiant_id)
        if not etudiant_rec:
            raise ValidationError("Étudiant introuvable.")
        etudiant_domain = cls.to_domain_user(etudiant_rec)
        if not isinstance(etudiant_domain, Etudiant):
            raise AuthorizationError("Seuls les étudiants reçoivent des recommandations.")

        mentor_recs = UserRecord.query.filter_by(role="mentor", actif=True).all()
        mentor_map: dict[int, UserRecord] = {}
        mentors_domain: list[Mentor] = []
        for mr in mentor_recs:
            m_dom = cls.to_domain_user(mr)
            if isinstance(m_dom, Mentor):
                mentors_domain.append(m_dom)
                mentor_map[m_dom.id] = mr

        moteur: MoteurRecommandation
        if strategie == "reputation":
            moteur = RecommandationReputation(mentors=mentors_domain, top_n=top_n, min_evaluations=1)
        else:
            moteur = RecommandationCompetences(mentors=mentors_domain, top_n=top_n, seuil_min=0.05)

        classement = moteur.recommander(etudiant_domain)
        return [(mentor, score_val, mentor_map[mentor.id]) for mentor, score_val in classement]

    # ------------------------------------------------------------------
    # Modération & Administration
    # ------------------------------------------------------------------
    @classmethod
    def moderer_evaluation(cls, admin_id: int, evaluation_id: int, motif: str) -> None:
        admin_rec = db.session.get(UserRecord, admin_id)
        ev_rec = db.session.get(EvaluationRecord, evaluation_id)
        if not admin_rec or admin_rec.role != "administrateur":
            raise AuthorizationError("Action réservée à un administrateur.")
        if not ev_rec:
            raise ValidationError("Évaluation introuvable.")

        admin_domain = cls.to_domain_user(admin_rec)
        assert isinstance(admin_domain, Administrateur)
        decision = admin_domain.moderer(ev_rec.commentaire or "Note sans commentaire", motif=motif)

        ev_rec.moderee = True
        admin_rec.actions_json = json.dumps(admin_domain.actions)
        db.session.add(
            ModerationLogRecord(
                admin_id=admin_id,
                cible_type="Evaluation",
                cible_id=ev_rec.id,
                motif=motif,
                contenu_extrait=decision,
            )
        )
        db.session.commit()
