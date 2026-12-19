from app.models import (
    Categorie,
    Competence,
    CompetenceMaitrisee,
    Etudiant,
    Mentor,
    MoteurRecommandation,
    Niveau,
    RecommandationCompetences,
    RecommandationReputation,
)


def _build_sample_actors():
    c_ml = Competence(1, "Machine Learning", Categorie.INTELLIGENCE_ARTIFICIELLE)
    c_flask = Competence(2, "Flask & Web", Categorie.GENIE_LOGICIEL)
    c_docker = Competence(3, "Docker", Categorie.SYSTEMES_RESEAUX)

    etu = Etudiant(
        id=10,
        nom="Youssef",
        email="youssef@knowlink.ma",
        mot_de_passe="pass123",
        objectifs=["Maîtriser Machine Learning", "Construire une app Flask"],
    )

    m1 = Mentor(id=1, nom="Nadia", email="nadia@knowlink.ma", mot_de_passe="pass123", note_moyenne=4.9, capacite_max=5)
    m1.nb_evaluations = 5
    m1.ajouter_competence_maitrisee(CompetenceMaitrisee(c_ml, Niveau.EXPERT, validee=True))

    m2 = Mentor(id=2, nom="Imane", email="imane@knowlink.ma", mot_de_passe="pass123", note_moyenne=4.8, capacite_max=5)
    m2.nb_evaluations = 4
    m2.ajouter_competence_maitrisee(CompetenceMaitrisee(c_flask, Niveau.EXPERT, validee=True))
    m2.ajouter_competence_maitrisee(CompetenceMaitrisee(c_ml, Niveau.INTERMEDIAIRE, validee=True))

    m3 = Mentor(id=3, nom="Mehdi", email="mehdi@knowlink.ma", mot_de_passe="pass123", note_moyenne=4.2, capacite_max=5)
    m3.nb_evaluations = 0
    m3.ajouter_competence_maitrisee(CompetenceMaitrisee(c_docker, Niveau.EXPERT, validee=True))

    return etu, [m1, m2, m3]


def test_recommandation_competences_polymorphism():
    etu, mentors = _build_sample_actors()
    moteur: MoteurRecommandation = RecommandationCompetences(mentors=mentors, top_n=2, seuil_min=0.05)

    res = moteur.recommander(etu)
    assert len(res) == 2
    noms = [m.nom for m, _ in res]
    assert "Mehdi" not in noms
    assert res[0][1] >= res[1][1]


def test_recommandation_reputation_filtering_and_sorting():
    etu, mentors = _build_sample_actors()
    moteur: MoteurRecommandation = RecommandationReputation(mentors=mentors, top_n=5, min_evaluations=1)

    res = moteur.recommander(etu)
    noms = [m.nom for m, _ in res]
    assert noms == ["Nadia", "Imane"]
    assert res[0][1] > res[1][1]
