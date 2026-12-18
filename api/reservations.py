"""Domaine Réservations : consulter, créer et annuler des réservations."""

from flask import Blueprint, jsonify, request
from psycopg2.errors import ExclusionViolation

from base import lire, ecrire, erreur, lire_date

reservations = Blueprint("reservations", __name__)

CHAMPS = ("id_reservation, id_client, id_vehicule, "
          "debut::text AS debut, fin::text AS fin, statut")


@reservations.get("/api/reservations")
def liste_reservations():
    return jsonify(lire(f"SELECT {CHAMPS} FROM reservation ORDER BY id_reservation"))


@reservations.post("/api/reservations")
def creer_reservation():
    corps = request.get_json(silent=True) or {}
    id_client = corps.get("client_id")
    id_vehicule = corps.get("vehicule_id")
    debut = lire_date(corps.get("debut"))
    fin = lire_date(corps.get("fin"))

    # 1. Contrôle des entrées
    if not isinstance(id_client, int) or not isinstance(id_vehicule, int):
        return erreur(400, "client_id et vehicule_id doivent être des entiers.")
    if not debut or not fin:
        return erreur(400, "Dates attendues au format AAAA-MM-JJ.")
    if fin <= debut:
        return erreur(400, "La date de fin doit être après la date de début.")

    # 2. Le client et le véhicule doivent exister
    if not lire("SELECT 1 FROM client WHERE id_client = %s", (id_client,)):
        return erreur(404, "Client inconnu.")
    vehicule = lire("SELECT statut FROM vehicule WHERE id_vehicule = %s", (id_vehicule,))
    if not vehicule:
        return erreur(404, "Véhicule inconnu.")
    if vehicule[0]["statut"] != "en_service":
        return erreur(409, "Ce véhicule n'est pas en service.")

    # 3. Insertion en transaction : la base refuse tout chevauchement
    try:
        reservation = ecrire(
            f"INSERT INTO reservation (id_client, id_vehicule, debut, fin) "
            f"VALUES (%s, %s, %s, %s) RETURNING {CHAMPS}",
            (id_client, id_vehicule, debut, fin),
        )
    except ExclusionViolation:
        return erreur(409, "Ce véhicule est déjà réservé sur cette période.")

    return jsonify(reservation), 201


@reservations.delete("/api/reservations/<int:id_reservation>")
def annuler_reservation(id_reservation):
    # Annulation logique : on change le statut, on garde l'historique.
    annulee = ecrire(
        "UPDATE reservation SET statut = 'annulee' "
        "WHERE id_reservation = %s AND statut = 'active' RETURNING id_reservation",
        (id_reservation,),
    )
    if annulee:
        return "", 204

    if lire("SELECT 1 FROM reservation WHERE id_reservation = %s", (id_reservation,)):
        return erreur(409, "Cette réservation est déjà annulée.")
    return erreur(404, "Réservation inconnue.")
