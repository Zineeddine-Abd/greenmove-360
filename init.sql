-- GreenMove 360 : base du prototype de réservation.
-- Ce script crée les tables puis ajoute des données de test.
-- Toutes les données sont fictives.

-- Extension nécessaire pour interdire les chevauchements de dates.
CREATE EXTENSION IF NOT EXISTS btree_gist;

-- Référentiel client : l'email est l'identifiant unique.
CREATE TABLE client (
    id_client  SERIAL PRIMARY KEY,
    email      VARCHAR(120) NOT NULL UNIQUE,
    nom        VARCHAR(60)  NOT NULL,
    prenom     VARCHAR(60)  NOT NULL,
    telephone  VARCHAR(20)
);

-- Référentiel véhicule : l'immatriculation (ou le numéro de flotte) est unique.
CREATE TABLE vehicule (
    id_vehicule     SERIAL PRIMARY KEY,
    immatriculation VARCHAR(20)  NOT NULL UNIQUE,
    type            VARCHAR(20)  NOT NULL CHECK (type IN ('voiture', 'velo', 'trottinette')),
    statut          VARCHAR(20)  NOT NULL DEFAULT 'en_service'
                    CHECK (statut IN ('en_service', 'maintenance', 'hors_service')),
    tarif_jour      NUMERIC(8,2) NOT NULL CHECK (tarif_jour > 0)
);

-- Une réservation relie un client et un véhicule sur une période.
-- La date de fin est exclusive : du 10 au 12 = nuits du 10 et du 11.
CREATE TABLE reservation (
    id_reservation SERIAL PRIMARY KEY,
    id_client      INT  NOT NULL REFERENCES client (id_client),
    id_vehicule    INT  NOT NULL REFERENCES vehicule (id_vehicule),
    debut          DATE NOT NULL,
    fin            DATE NOT NULL,
    statut         VARCHAR(10) NOT NULL DEFAULT 'active'
                   CHECK (statut IN ('active', 'annulee')),
    cree_le        TIMESTAMP NOT NULL DEFAULT now(),
    CONSTRAINT fin_apres_debut CHECK (fin > debut),
    -- Deux réservations actives du même véhicule ne peuvent pas se chevaucher.
    -- La base applique cette règle même si deux demandes arrivent en même temps.
    CONSTRAINT pas_de_chevauchement EXCLUDE USING gist (
        id_vehicule WITH =,
        daterange(debut, fin, '[)') WITH &&
    ) WHERE (statut = 'active')
);

-- Table de correspondance du MDM : relie les identifiants des anciens
-- systèmes (CRM, ERP, portail web) au client de référence.
CREATE TABLE client_source (
    source     VARCHAR(10) NOT NULL CHECK (source IN ('CRM', 'ERP', 'WEB')),
    id_source  VARCHAR(20) NOT NULL,
    id_client  INT NOT NULL REFERENCES client (id_client),
    valide_par VARCHAR(60) NOT NULL,
    PRIMARY KEY (source, id_source)
);

-- Données de test ----------------------------------------------------------

INSERT INTO client (email, nom, prenom, telephone) VALUES
    ('paul.martin@exemple.fr',    'Martin',  'Paul',   '+33601020304'),
    ('lina.benali@exemple.fr',    'Benali',  'Lina',   '+33611223344'),
    ('hugo.lefebvre@exemple.fr',  'Lefebvre','Hugo',   '+33622334455'),
    ('sarah.nguyen@exemple.fr',   'Nguyen',  'Sarah',  '+33633445566'),
    ('yanis.moreau@exemple.fr',   'Moreau',  'Yanis',  '+33644556677');

INSERT INTO vehicule (immatriculation, type, statut, tarif_jour) VALUES
    ('GM-101-AA', 'voiture',     'en_service',  59.00),
    ('VELO-0042', 'velo',        'en_service',  15.00),
    ('TROT-0107', 'trottinette', 'en_service',   9.00),
    ('GM-204-BB', 'voiture',     'en_service',  65.00),
    ('GM-305-CC', 'voiture',     'maintenance', 59.00);

INSERT INTO reservation (id_client, id_vehicule, debut, fin) VALUES
    (1, 1, '2027-01-09', '2027-01-13'),
    (2, 2, '2027-01-15', '2027-01-17'),
    (3, 3, '2027-01-20', '2027-01-21');

-- Exemple de l'énoncé : C001, CL458 et WEB23 désignent le même client.
INSERT INTO client_source (source, id_source, id_client, valide_par) VALUES
    ('CRM', 'C001',  1, 'Responsable Data'),
    ('ERP', 'CL458', 1, 'Responsable Data'),
    ('WEB', 'WEB23', 1, 'Responsable Data');
