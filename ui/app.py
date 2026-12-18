"""Interface GreenMove : choisir un client, réserver et annuler."""

import os
from datetime import date, timedelta

import requests
import streamlit as st

API = os.environ.get("API_URL", "http://localhost:5000")

st.set_page_config(page_title="GreenMove : réservation")
st.title("GreenMove : réservation de véhicules")

# Message gardé d'un affichage à l'autre (après une action)
if "message" in st.session_state:
    niveau, texte = st.session_state.pop("message")
    getattr(st, niveau)(texte)

# 1. Choisir un client
clients = requests.get(f"{API}/api/clients").json()
client = st.selectbox(
    "Client",
    clients,
    format_func=lambda c: f"{c['prenom']} {c['nom']} ({c['email']})",
)

# 2. Choisir une période (la date de fin n'est pas incluse)
col_debut, col_fin = st.columns(2)
debut = col_debut.date_input("Début", date.today() + timedelta(days=1))
fin = col_fin.date_input("Fin (exclue)", date.today() + timedelta(days=3))

# 3. Voir les véhicules disponibles et réserver
st.subheader("Véhicules disponibles")
rep = requests.get(
    f"{API}/api/vehicules/disponibles",
    params={"debut": debut.isoformat(), "fin": fin.isoformat()},
)

if rep.status_code != 200:
    st.error(rep.json()["erreur"])
elif not rep.json():
    st.info("Aucun véhicule disponible sur cette période.")
else:
    vehicule = st.radio(
        "Véhicule",
        rep.json(),
        format_func=lambda v: f"{v['immatriculation']}, {v['type']}, {v['tarif_jour']} € par jour",
    )
    if st.button("Réserver", type="primary"):
        r = requests.post(f"{API}/api/reservations", json={
            "client_id": client["id_client"],
            "vehicule_id": vehicule["id_vehicule"],
            "debut": debut.isoformat(),
            "fin": fin.isoformat(),
        })
        if r.status_code == 201:
            st.session_state.message = ("success", f"Réservation n°{r.json()['id_reservation']} créée.")
        else:
            st.session_state.message = ("error", r.json()["erreur"])
        st.rerun()

# 4. Réservations actives du client, avec annulation
st.subheader("Réservations du client")
actives = [
    r for r in requests.get(f"{API}/api/reservations").json()
    if r["id_client"] == client["id_client"] and r["statut"] == "active"
]

if not actives:
    st.write("Aucune réservation active.")

for r in actives:
    ligne, bouton = st.columns([4, 1])
    ligne.write(f"Réservation n°{r['id_reservation']} : véhicule {r['id_vehicule']}, du {r['debut']} au {r['fin']}")
    if bouton.button("Annuler", key=f"annuler-{r['id_reservation']}"):
        requests.delete(f"{API}/api/reservations/{r['id_reservation']}")
        st.session_state.message = ("success", f"Réservation n°{r['id_reservation']} annulée.")
        st.rerun()
