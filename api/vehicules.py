"""Domaine Véhicules : consulter la flotte et les véhicules disponibles."""

from flask import Blueprint, jsonify, request

from base import lire, erreur, lire_date

vehicules = Blueprint("vehicules", __name__)

CHAMPS = "id_vehicule, immatriculation, type, statut, tarif_jour::float AS tarif_jour"


@vehicules.get("/api/vehicules")
def liste_vehicules():
    return jsonify(lire(f"SELECT {CHAMPS} FROM vehicule ORDER BY id_vehicule"))


@vehicules.get("/api/vehicules/disponibles")
def vehicules_disponibles():
    debut = lire_date(request.args.get("debut"))
    fin = lire_date(request.args.get("fin"))

    if not debut or not fin:
        return erreur(400, "Dates attendues au format AAAA-MM-JJ.")
    if fin <= debut:
        return erreur(400, "La date de fin doit être après la date de début.")

    # Un véhicule est disponible s'il est en service et
    # qu'aucune réservation active ne croise la période demandée.
    sql = f"""
        SELECT {CHAMPS} FROM vehicule v
        WHERE v.statut = 'en_service'
          AND NOT EXISTS (
              SELECT 1 FROM reservation r
              WHERE r.id_vehicule = v.id_vehicule
                AND r.statut = 'active'
                AND r.debut < %s AND r.fin > %s
          )
        ORDER BY v.id_vehicule
    """
    return jsonify(lire(sql, (fin, debut)))
