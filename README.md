# Moustachir — Pipeline d'analyse de données

## Structure du projet

```
moustachir/
│
├── data/
│   ├── raw/                    ← Mettre ici les fichiers source originaux
│   │   ├── website__1_.xlsx
│   │   ├── Prospection_Evenementielle.xlsx
│   │   ├── Prospection_Classique.xlsx
│   │   └── Campagnes_Marketing.csv
│   │
│   ├── csv_export/             ← Généré par le script 01
│   └── clean/                  ← Généré par le script 02
│
├── outputs/
│   └── charts/                 ← Graphiques générés par le script 04
│
├── 01_extract_to_csv.py        ← Étape 1 : extraction
├── 02_clean_normalize.py       ← Étape 2 : nettoyage
├── 03_compute_kpis.py          ← Étape 3 : calcul KPIs
├── 04_visualize.py             ← Étape 4 : graphiques
├── requirements.txt
└── README.md
```

---

## Installation et lancement sur VS Code

### 1. Installer Python
Télécharger Python 3.11+ sur https://python.org/downloads
Cocher "Add Python to PATH" pendant l'installation.

### 2. Ouvrir le projet dans VS Code
```
File → Open Folder → sélectionner le dossier "moustachir"
```

### 3. Installer l'extension Python dans VS Code
- Aller dans Extensions (Ctrl+Shift+X)
- Chercher "Python" (Microsoft)
- Installer

### 4. Ouvrir un terminal intégré
```
Terminal → New Terminal   (ou Ctrl+`)
```

### 5. Créer un environnement virtuel (recommandé)
```bash
# Dans le terminal VS Code :
python -m venv venv

# Activer l'environnement :
# Windows :
venv\Scripts\activate
# Mac/Linux :
source venv/bin/activate
```

### 6. Installer les dépendances
```bash
pip install -r requirements.txt
```

### 7. Placer les fichiers source
Copier les 4 fichiers originaux dans `data/raw/` :
- `website__1_.xlsx`
- `Prospection_Evenementielle.xlsx`
- `Prospection_Classique.xlsx`
- `Campagnes_Marketing.csv`

### 8. Lancer le pipeline dans l'ordre

```bash
# Étape 1 : extraire tous les onglets en CSV
python 01_extract_to_csv.py

# Étape 2 : nettoyer et normaliser
python 02_clean_normalize.py

# Étape 3 : calculer les KPIs
python 03_compute_kpis.py

# Étape 4 : générer les graphiques
python 04_visualize.py
```

Ou en une seule commande (Windows) :
```bash
python 01_extract_to_csv.py && python 02_clean_normalize.py && python 03_compute_kpis.py && python 04_visualize.py
```

---

## Qu'est-ce qu'un pipeline ? (explication)

Un **pipeline de données** c'est une chaîne d'étapes séquentielles où
chaque script prend des fichiers en entrée et produit des fichiers en sortie
que le script suivant va lire.

```
Fichiers bruts (xlsx, csv)
        ↓ Script 01
CSV propres par onglet
        ↓ Script 02
CSV nettoyés et normalisés
        ↓ Script 03
CSV KPIs calculés
        ↓ Script 04
Graphiques PNG
```

**Pourquoi cette structure ?**
- Chaque étape est indépendante et rejouable
- Si on corrige une donnée dans le fichier source, on relance juste 01 → 02 → ...
- On peut déboguer chaque étape séparément
- C'est la même logique qu'un pipeline ETL professionnel (Extract, Transform, Load)

---

## Fichiers CSV produits

### data/csv_export/  (bruts, directement lisibles par Power BI)
| Fichier | Source | Lignes |
|---------|--------|--------|
| workshops_all.csv | website__1_.xlsx (4 onglets fusionnés) | 1510 |
| workshop_*.csv | Un fichier par atelier | 311-438 |
| prospection_evenementielle.csv | Evenementielle - liste finale | 531 |
| prospection_mailing.csv | Evenementielle - mailing | 531 |
| campagnes_marketing.csv | Campagnes_Marketing.csv | 465 |
| leads_classique.csv | Classique - Leads_Classique | 210 |
| clients.csv | Classique - Clients | 84 |
| missions.csv | Classique - Missions | 270 |
| finance_mensuelle.csv | Classique - Finance_Mensuelle | 17 |
| rfm_clients.csv | Classique - RFM_Clients | 84 |

### outputs/  (KPIs prêts à visualiser)
| Fichier | Contenu |
|---------|---------|
| kpi_funnel_global.csv | Entonnoir commercial toutes sources |
| kpi_conversion_par_canal.csv | Taux de conversion par canal |
| kpi_performance_vendeur.csv | CA et ticket moyen par vendeur |
| kpi_performance_service.csv | Performance par ligne de service |
| kpi_performance_evenement.csv | Résultats par événement |
| kpi_campagnes_meta.csv | CPL et conversion Meta Ads |
| kpi_finance_mensuelle.csv | CA et marge mois par mois |
| kpi_clients_health.csv | Répartition health score |
| kpi_rfm_segments.csv | Segments RFM |

---

## Utiliser avec Power BI ou Looker Studio

**Power BI Desktop :**
1. Accueil → Obtenir des données → Texte/CSV
2. Sélectionner n'importe quel fichier dans `outputs/`
3. Répéter pour chaque fichier KPI voulu
4. Dans le modèle, relier les tables sur `canal_source`, `desired_service`, etc.

**Looker Studio (Google) :**
1. Importer les CSV dans Google Sheets
2. Dans Looker Studio : Ajouter une source de données → Sheets

---

## Points importants sur la data

### Colonnes décalées (Workshop 2)
Le fichier Excel "Workshop 2 Comptabilité" a ses colonnes dans l'ordre :
`full_name | phone_number | email_address` (pas `full_name | email | phone`).
Le script 01 le gère automatiquement.

### Workshop 3 sans téléphone
L'onglet Leadership n'a que 2 colonnes (nom + email). La colonne
`phone_number` est ajoutée comme NULL dans le CSV fusionné.

### Noms vendeurs incohérents
"TOURI Maroua", "Touri maroua", "Touri", "Maroua" → tous normalisés
en "Touri Maroua" par le script 02.

### Données augmentées
Les onglets Clients, Missions, Finance_Mensuelle et RFM_Clients de
Prospection_Classique.xlsx ont été enrichis synthétiquement pour
compléter les KPIs manquants. Les tendances sont représentatives
mais les chiffres exacts sont illustratifs.
