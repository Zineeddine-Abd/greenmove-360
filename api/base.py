"""Outils communs : connexion à la base et réponses d'erreur."""

import os
from datetime import date

import psycopg2
from psycopg2.extras import RealDictCursor
from flask import jsonify


def connexion():
    """Ouvre une connexion PostgreSQL à partir des variables d'environnement."""
    return psycopg2.connect(
        host=os.environ["DB_HOST"],
        dbname=os.environ["DB_NAME"],
        user=os.environ["DB_USER"],
        password=os.environ["DB_PASSWORD"],
        cursor_factory=RealDictCursor,
    )


def lire(sql, params=()):
    """Exécute une requête de lecture et renvoie toutes les lignes."""
    cnx = connexion()
    try:
        with cnx.cursor() as cur:
            cur.execute(sql, params)
            return cur.fetchall()
    finally:
        cnx.close()


def ecrire(sql, params=()):
    """Exécute une écriture dans une transaction et renvoie la ligne retournée."""
    cnx = connexion()
    try:
        with cnx:  # valide la transaction, ou l'annule en cas d'erreur
            with cnx.cursor() as cur:
                cur.execute(sql, params)
                return cur.fetchone()
    finally:
        cnx.close()


def erreur(code, message):
    """Réponse JSON d'erreur avec son code HTTP."""
    return jsonify({"erreur": message}), code


def lire_date(texte):
    """Convertit 'AAAA-MM-JJ' en date. Renvoie None si le format est faux."""
    try:
        return date.fromisoformat(texte)
    except (TypeError, ValueError):
        return None
