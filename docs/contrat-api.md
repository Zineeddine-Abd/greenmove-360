# Contrat de l'API GreenMove

Format des échanges : JSON. Dates au format `AAAA-MM-JJ`. La date de fin est exclue.

## Codes de réponse

| Code | Signification |
|---|---|
| 200 | Lecture réussie |
| 201 | Création réussie |
| 204 | Annulation réussie |
| 400 | Entrée invalide |
| 404 | Ressource inconnue |
| 409 | Conflit (email déjà utilisé, véhicule déjà réservé ou pas en service) |

En cas d'erreur, la réponse contient un message : `{"erreur": "..."}`.

## Endpoints

| Méthode | Endpoint | Entrée | Sortie | Codes |
|---|---|---|---|---|
| GET | `/api/clients` | Aucune | Liste des clients | 200 |
| POST | `/api/clients` | `email`, `nom`, `prenom`, `telephone` (facultatif) | Client créé | 201, 400, 409 |
| GET | `/api/vehicules` | Aucune | Liste des véhicules | 200 |
| GET | `/api/vehicules/disponibles` | `?debut=…&fin=…` | Véhicules en service et libres sur la période | 200, 400 |
| GET | `/api/reservations` | Aucune | Liste des réservations | 200 |
| POST | `/api/reservations` | `client_id`, `vehicule_id`, `debut`, `fin` | Réservation créée | 201, 400, 404, 409 |
| DELETE | `/api/reservations/{id}` | Aucune | Rien | 204, 404, 409 |

## Exemple

Requête :

```
POST /api/reservations
{"client_id": 1, "vehicule_id": 4, "debut": "2027-01-10", "fin": "2027-01-12"}
```

Réponse `201` :

```
{"id_reservation": 4, "id_client": 1, "id_vehicule": 4,
 "debut": "2027-01-10", "fin": "2027-01-12", "statut": "active"}
```

Si le véhicule est déjà réservé sur cette période, la réponse est `409` :

```
{"erreur": "Ce véhicule est déjà réservé sur cette période."}
```
