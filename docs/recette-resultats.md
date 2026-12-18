# Recette GreenMove : résultats

Préconditions : base neuve (`docker compose down -v` puis `up`), API sur localhost:5000.

| Test | Date | Action | Requête | Attendu | Obtenu | Statut |
|---|---|---|---|---|---|---|
| T01 | 18/12/2026 22:36 | Lister les clients | `GET /api/clients` | 200, 5 clients | 200, 5 clients | OK |
| T02 | 18/12/2026 22:36 | Créer un client avec un email existant | `POST /api/clients` | 409 | 409 : Un client existe déjà avec cet email. | OK |
| T03 | 18/12/2026 22:36 | Fin avant début | `POST /api/reservations` | 400 | 400 : La date de fin doit être après la date de début. | OK |
| T04 | 18/12/2026 22:36 | Client inconnu | `POST /api/reservations` | 404 | 404 : Client inconnu. | OK |
| T05 | 18/12/2026 22:36 | Véhicule 1, 10-12 janvier 2027 | `POST /api/reservations` | 409 | 409 : Ce véhicule est déjà réservé sur cette période. | OK |
| T06 | 18/12/2026 22:36 | Véhicule 4, 10-12 janvier 2027 | `POST /api/reservations` | 201 | 201 : réservation n°5 créée | OK |
| T07 | 18/12/2026 22:36 | Annuler la réservation de T06 | `DELETE /api/reservations/5` | 204 | 204 | OK |
| T08 | 18/12/2026 22:36 | Recréer T06 | `POST /api/reservations` | 201 | 201 : réservation n°6 créée | OK |
| T10 | 18/12/2026 22:36 | Deux demandes simultanées | `2 x POST /api/reservations` | 201 + 409, une seule création | codes [201, 409], 1 réservation créée | OK |
| T09 | 18/12/2026 22:37 | Redémarrer les conteneurs | `docker compose down puis up, GET /api/reservations` | Données conservées | 6 réservations, T08 présente : True | OK |
