# GreenMove 360 : prototype de réservation

Prototype du projet d'Architecture des SI (INF4103, ESIEA).
Il couvre uniquement le domaine **réservation** : choisir un client, voir les véhicules disponibles sur une période, réserver et annuler.

## Ce que contient le dépôt

```
greenmove-360/
  compose.yaml        lance la base, l'API et l'interface
  init.sql            tables et données de test (fictives)
  .env.example        modèle des variables de connexion
  api/                API Flask : domaines clients, véhicules, réservations
  ui/                 interface Streamlit
  tests/recette.py    tests T01 à T10 de l'énoncé
  docs/               contrat d'API, résultats et captures de recette
```

Trois conteneurs tournent ensemble :

| Conteneur | Rôle | Adresse |
|---|---|---|
| `db` | PostgreSQL 16, données persistantes | non exposé |
| `api` | API REST Flask | http://localhost:5000 |
| `ui` | Interface Streamlit | http://localhost:8501 |

## Prérequis

- Docker Desktop démarré
- Python 3 (seulement pour lancer les tests)

Vérifier l'installation :

```
docker --version
docker compose version
```

## Démarrer

1. Créer le fichier `.env` à partir du modèle, puis changer le mot de passe :

   ```
   cp .env.example .env              # Linux / macOS
   Copy-Item .env.example .env       # Windows PowerShell
   ```

2. Construire et lancer :

   ```
   docker compose up --build -d
   docker compose ps
   ```

3. Ouvrir l'interface : http://localhost:8501

Pour voir les journaux : `docker compose logs`.
Pour arrêter : `docker compose down`.

## Tester (recette T01 à T10)

Les tests se lancent sur une **base neuve** :

```
docker compose down -v
docker compose up --build -d
python tests/recette.py
```

Puis le test T09 (persistance après redémarrage) :

```
docker compose down
docker compose up -d
python tests/recette.py --t09
```

Les résultats sont écrits dans `docs/recette-resultats.md`. Les captures de la recette du 18/12/2026 sont dans `docs/preuves`.

Exemple d'appel manuel (sous PowerShell, utiliser `curl.exe`) :

```
curl http://localhost:5000/api/clients
curl -X POST http://localhost:5000/api/reservations -H "Content-Type: application/json" -d "{\"client_id\":1,\"vehicule_id\":4,\"debut\":\"2027-01-10\",\"fin\":\"2027-01-12\"}"
```

## Règles appliquées

- Les dates sont au format `AAAA-MM-JJ`. La date de fin est exclue.
- La date de fin doit être après la date de début.
- Le client et le véhicule doivent exister, et le véhicule doit être en service.
- Deux réservations actives d'un même véhicule ne peuvent pas se chevaucher. La base de données applique cette règle, même pour deux demandes simultanées.
- Une annulation ne supprime rien : la réservation passe au statut `annulee`.
- L'email d'un client est normalisé (minuscules, sans espaces) et unique.

## Sécurité du prototype

- Les identifiants de la base sont dans `.env`, qui n'est pas publié (voir `.gitignore`).
- PostgreSQL n'a pas de port ouvert : seule l'API y accède, dans le réseau Docker.
- L'API et l'interface n'écoutent que sur le poste local (`127.0.0.1`).
- Ce prototype n'est pas un déploiement de production.
