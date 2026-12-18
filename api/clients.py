"""Domaine Clients : consulter et créer des clients."""

import re

from flask import Blueprint, jsonify, request
from psycopg2.errors import UniqueViolation

from base import lire, ecrire, erreur

clients = Blueprint("clients", __name__)

CHAMPS = "id_client, email, nom, prenom, telephone"


@clients.get("/api/clients")
def liste_clients():
    return jsonify(lire(f"SELECT {CHAMPS} FROM client ORDER BY id_client"))


@clients.post("/api/clients")
def creer_client():
    corps = request.get_json(silent=True) or {}

    # Normalisation : email en minuscules, téléphone sans espaces ni points.
    email = str(corps.get("email", "")).strip().lower()
    nom = str(corps.get("nom", "")).strip()
    prenom = str(corps.get("prenom", "")).strip()
    telephone = re.sub(r"[^\d+]", "", str(corps.get("telephone", ""))) or None

    if not re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", email):
        return erreur(400, "Email invalide.")
    if not nom or not prenom:
        return erreur(400, "Le nom et le prénom sont obligatoires.")

    try:
        client = ecrire(
            f"INSERT INTO client (email, nom, prenom, telephone) "
            f"VALUES (%s, %s, %s, %s) RETURNING {CHAMPS}",
            (email, nom, prenom, telephone),
        )
    except UniqueViolation:
        return erreur(409, "Un client existe déjà avec cet email.")

    return jsonify(client), 201
