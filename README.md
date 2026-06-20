# Moustachir Platform — Module Data Warehouse & Analytics

Ce module centralise, nettoie, transforme et restitue sous forme de KPI décisionnels et d'API les données de prospection issues des 5 services de Moustachir :
- Moustachir Consulting
- Moustachir COM (web/mobile dev)
- Moustachir Academy (professional training)
- Moustachir Rentabilité
- Idarati

---

## 1. Architecture du Système

Le système est structuré selon un schéma en étoile (Star Schema) hébergé sur **PostgreSQL**. Les transformations s'exécutent en temps réel (Micro-batch ETL en Python) via le backend **FastAPI**, qui expose également l'API REST. Le tableau de bord **React (Vite)** affiche les metrics et charts interactifs.

```mermaid
graph TD
    A[Fichiers Sources: CSV/XLSX] -->|Upload Multipart API| B(FastAPI Backend)
    B -->|1. Validation & Clean| C[ETL transformers.py]
    C -->|2. Stockage Fichier Brut| D[(Dossier Local /raw)]
    C -->|3. Dédoublonnage & Jointure| E[(Base PostgreSQL 15)]
    E -->|Staging tables| F[FACT_LEAD / DIM_PROSPECT]
    F -->|Rafraîchissement automatique| G[Materialized Views - KPI Layer]
    G -->|Lectures Rapides <500ms| B
    B -->|Données JSON| H[React Dashboard UI]
```

---

## 2. Installation Locale (Docker Compose)

### Prérequis
- [Docker & Docker Compose](https://www.docker.com/) installés.

### Lancement des services
Dans le dossier racine `moustachir_analytics`, exécutez la commande suivante :
```bash
docker-compose up --build
```
Cette commande démarre 3 conteneurs :
1. **db** (Port `5432`): Base PostgreSQL 15, configurée automatiquement avec les tables, clés étrangères, index, partitions par année, ainsi que le jeu de données initial (graines de dimensions, commerciaux normalisés, comptes démo).
2. **api** (Port `8000`): Service FastAPI, gère les téléchargements de fichiers et expose la documentation OpenAPI sur [http://localhost:8000/docs](http://localhost:8000/docs).
3. **frontend** (Port `5173`): Serveur de développement du tableau de bord React.

### Utilisateurs de démonstration (Mots de passe : `admin_password_2026`)
- **Administrateur** : `admin@moustachir.dz` (Accès complet : importations, règles, dashboard)
- **Manager** : `manager@moustachir.dz` (Lecture seule dashboard complet)
- **Analyste** : `analyst@moustachir.dz` (Lecture dashboard + liste prospects)
- **Commercial** : `salesman@moustachir.dz` (Lecture restreinte à ses propres performances uniquement)

---

## 3. Lancer les Tests Unitaires
Vous pouvez exécuter les tests unitaires de nettoyage des données et de normalisation en lançant la commande suivante dans le conteneur backend :
```bash
docker-compose exec api pytest -v tests/
```

---

## 4. Comment ajouter une nouvelle source de données

Pour ajouter une 5ème ou 6ème source de données sans briser le schéma existant :

### Étape 1 : Mettre à jour les dimensions
1. Si la nouvelle source correspond à un nouveau canal d'acquisition, ajoutez son code dans `DIM_CHANNEL` (ex: `social_media`).
2. Si des services supplémentaires sont vendus, ajoutez-les dans `DIM_SERVICE`.

### Étape 2 : Ajouter la logique de détection dans `pipeline.py`
Dans `app/etl/pipeline.py`, mettez à jour `detect_source_type` pour reconnaître le nom du fichier :
```python
if fn.startswith("nouveau_canal"):
    return "social_media"
```

### Étape 3 : Ajouter le Parser spécifique dans `pipeline.py`
Dans la fonction `process_file_ingestion`, implémentez le bloc de lecture pour le format du fichier (ex: JSON ou CSV délimité par des points-virgules) :
```python
elif source_type == "social_media":
    df = pd.read_json(io.BytesIO(file_bytes))
    # Valider le schéma brut attendu
```

### Étape 4 : Mapper les colonnes vers les Transformers Universels
Pendant la boucle de traitement de ligne dans `process_file_ingestion`, lisez et transformez les champs correspondants :
```python
email, is_valid_email = clean_email(row.get("user_email"))
phone_raw, phone_norm = normalize_phone(row.get("user_phone"))
```
Puis, insérez le tuple nettoyé dans la liste `valid_records` pour l'upsert automatique.
