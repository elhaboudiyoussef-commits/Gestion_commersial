# Gestion Commerciale

Application desktop de gestion commerciale développée en Python.

## Fonctionnalités

- **Catégories** : créer, modifier, supprimer, lister.
- **Produits** : référence, désignation, prix d'achat/vente, seuil d'alerte, catégorie.
- **Clients** : gestion avec recherche par nom, téléphone ou email.
- **Stock** : entrées/sorties avec historique et alertes de stock bas.
- **Commandes** : création, ajout de lignes, validation (déstockage), livraison, annulation.
- **Factures** : génération automatique, statut de paiement, export PDF.
- **Tableau de bord** : chiffre d'affaires, marge, top 5 produits, répartition CA.

## Stack

Python 3.x · customtkinter · mysql-connector-python · python-dotenv · matplotlib · reportlab

## Installation

```bash
cd ~/gestion_commerciale
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt