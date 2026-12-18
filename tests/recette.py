"""Recette GreenMove : exécute les tests T01 à T10 de l'énoncé.

Usage :
    python tests/recette.py          -> T01 à T08 et T10, sur une base neuve
    python tests/recette.py --t09    -> T09, après redémarrage des conteneurs

Les résultats sont écrits dans docs/recette-resultats.md (preuve de test).
Aucune bibliothèque à installer : seulement Python 3.
"""

import json
import sys
import threading
import urllib.error
import urllib.request
from datetime import datetime
from pathlib import Path

API = "http://localhost:5000"
RAPPORT = Path(__file__).resolve().parent.parent / "docs" / "recette-resultats.md"


def appel(methode, chemin, corps=None):
    """Envoie une requête HTTP et renvoie (code, réponse JSON ou None)."""
    donnees = json.dumps(corps).encode() if corps is not None else None
    req = urllib.request.Request(API + chemin, data=donnees, method=methode,
                                 headers={"Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(req) as rep:
            code, texte = rep.status, rep.read().decode()
    except urllib.error.HTTPError as e:
        code, texte = e.code, e.read().decode()
    return code, (json.loads(texte) if texte else None)


resultats = []


def resume(code, data):
    """Texte court du résultat : code HTTP et message ou numéro créé."""
    if isinstance(data, dict) and "erreur" in data:
        return f"{code} : {data['erreur']}"
    if isinstance(data, dict) and "id_reservation" in data:
        return f"{code} : réservation n°{data['id_reservation']} créée"
    return str(code)


def noter(test, action, requete, attendu, obtenu, ok):
    """Ajoute une ligne au rapport et l'affiche dans le terminal."""
    statut = "OK" if ok else "ÉCHEC"
    resultats.append((test, action, requete, attendu, obtenu, statut))
    print(f"{test}  {statut:5}  {action}  ->  {obtenu}")


def recette_principale():
    # T01 : la liste contient les 5 clients initiaux
    code, data = appel("GET", "/api/clients")
    noter("T01", "Lister les clients", "GET /api/clients",
          "200, 5 clients", f"{code}, {len(data)} clients", code == 200 and len(data) == 5)

    # T02 : email déjà utilisé (avec majuscules et espaces, normalisé par l'API)
    corps = {"email": "  Paul.Martin@exemple.fr ", "nom": "Martin", "prenom": "Paul"}
    code, data = appel("POST", "/api/clients", corps)
    noter("T02", "Créer un client avec un email existant", "POST /api/clients",
          "409", resume(code, data), code == 409)

    # T03 : date de fin avant la date de début
    corps = {"client_id": 1, "vehicule_id": 4, "debut": "2027-01-12", "fin": "2027-01-10"}
    code, data = appel("POST", "/api/reservations", corps)
    noter("T03", "Fin avant début", "POST /api/reservations",
          "400", resume(code, data), code == 400)

    # T04 : client inconnu
    corps = {"client_id": 999, "vehicule_id": 4, "debut": "2027-01-10", "fin": "2027-01-12"}
    code, data = appel("POST", "/api/reservations", corps)
    noter("T04", "Client inconnu", "POST /api/reservations",
          "404", resume(code, data), code == 404)

    # T05 : véhicule 1 déjà réservé du 9 au 13 janvier
    corps = {"client_id": 2, "vehicule_id": 1, "debut": "2027-01-10", "fin": "2027-01-12"}
    code, data = appel("POST", "/api/reservations", corps)
    noter("T05", "Véhicule 1, 10-12 janvier 2027", "POST /api/reservations",
          "409", resume(code, data), code == 409)

    # T06 : véhicule 4 libre sur la même période
    corps = {"client_id": 2, "vehicule_id": 4, "debut": "2027-01-10", "fin": "2027-01-12"}
    code, data = appel("POST", "/api/reservations", corps)
    id_t06 = data.get("id_reservation") if code == 201 else None
    noter("T06", "Véhicule 4, 10-12 janvier 2027", "POST /api/reservations",
          "201", resume(code, data), code == 201)

    # T07 : annuler la réservation de T06
    code, _ = appel("DELETE", f"/api/reservations/{id_t06}")
    noter("T07", "Annuler la réservation de T06", f"DELETE /api/reservations/{id_t06}",
          "204", str(code), code == 204)

    # T08 : recréer la même réservation (la période est libre après l'annulation)
    code, data = appel("POST", "/api/reservations", corps)
    noter("T08", "Recréer T06", "POST /api/reservations",
          "201", resume(code, data), code == 201)

    # T10 : deux demandes en même temps sur le même véhicule et la même période
    corps = {"client_id": 3, "vehicule_id": 2, "debut": "2027-02-01", "fin": "2027-02-03"}
    codes = []
    depart = threading.Barrier(2)

    def demande():
        depart.wait()  # les deux demandes partent ensemble
        codes.append(appel("POST", "/api/reservations", corps)[0])

    fils = [threading.Thread(target=demande) for _ in range(2)]
    for f in fils:
        f.start()
    for f in fils:
        f.join()

    _, liste = appel("GET", "/api/reservations")
    creees = [r for r in liste if r["id_vehicule"] == 2 and r["debut"] == "2027-02-01"
              and r["statut"] == "active"]
    noter("T10", "Deux demandes simultanées", "2 x POST /api/reservations",
          "201 + 409, une seule création",
          f"codes {sorted(codes)}, {len(creees)} réservation créée",
          sorted(codes) == [201, 409] and len(creees) == 1)


def recette_t09():
    # T09 : après redémarrage, la réservation recréée en T08 existe toujours
    _, liste = appel("GET", "/api/reservations")
    trouvee = any(r["id_vehicule"] == 4 and r["debut"] == "2027-01-10"
                  and r["statut"] == "active" for r in liste)
    noter("T09", "Redémarrer les conteneurs", "docker compose down puis up, GET /api/reservations",
          "Données conservées", f"{len(liste)} réservations, T08 présente : {trouvee}", trouvee)


def ecrire_rapport(ajout):
    """Écrit le tableau de résultats en Markdown (ou l'ajoute au rapport existant)."""
    horodatage = datetime.now().strftime("%d/%m/%Y %H:%M")
    lignes = []
    if not ajout:
        lignes += ["# Recette GreenMove : résultats", "",
                   "Préconditions : base neuve (`docker compose down -v` puis `up`), API sur localhost:5000.", "",
                   "| Test | Date | Action | Requête | Attendu | Obtenu | Statut |",
                   "|---|---|---|---|---|---|---|"]
    for test, action, requete, attendu, obtenu, statut in resultats:
        obtenu = obtenu.replace("|", "/")
        lignes.append(f"| {test} | {horodatage} | {action} | `{requete}` | {attendu} | {obtenu} | {statut} |")

    RAPPORT.parent.mkdir(exist_ok=True)
    with open(RAPPORT, "a" if ajout else "w", encoding="utf-8") as f:
        f.write("\n".join(lignes) + "\n")
    print(f"\nRapport : {RAPPORT}")


if __name__ == "__main__":
    t09 = "--t09" in sys.argv
    recette_t09() if t09 else recette_principale()
    ecrire_rapport(ajout=t09)
