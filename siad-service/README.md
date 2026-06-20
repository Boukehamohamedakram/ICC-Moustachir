# Service SIAD Moustachir — backend analytique & IA

Microservice **FastAPI** : couche décisionnelle du SIAD. Il lit les données (jamais
en écriture), applique le RBAC **CA vs Responsables**, calcule les KPIs, score le
churn (ML), évalue les alertes et génère des recommandations (LLM Gemini). La
plateforme **Next.js** consomme cette API et affiche les deux volets.

En **mode sample** (aucun DW branché), le service sert de **vrais chiffres** calculés
depuis les fichiers embarqués dans `app/data/samples/` — runnable sans aucune infra.

## Démarrer (VSCode / terminal)

```bash
python -m venv .venv
source .venv/bin/activate        # Windows : .venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env             # mode sample par défaut
python scripts/train_churn.py    # entraîne le modèle de churn (crée l'artefact)
uvicorn app.main:app --reload
```

- Docs interactives (Swagger) : http://localhost:8000/docs
- Santé : http://localhost:8000/health

## Tester le RBAC

```bash
TOKEN=$(python scripts/make_token.py responsable)   # ou : ca
curl -H "Authorization: Bearer $TOKEN" http://localhost:8000/v1/strategique/clients/sante
```

Dans Swagger : bouton **Authorize** (cadenas) → colle le token → tu peux tout tester.

## Endpoints

| Endpoint | Module | Accès |
|---|---|---|
| `GET /v1/strategique/finances/kpis` | A · Santé financière | CA + Responsable |
| `GET /v1/strategique/clients/sante` | B · Santé client (RFM, LTV, score, churn ML) | Responsable |
| `GET /v1/strategique/clients/{id}/sante` | B · Score d'un client | Responsable |
| `GET /v1/strategique/relation/interactions` | C · Relation client (NPS, inactifs) | Responsable |
| `GET /v1/strategique/fidelite/programme` | B · Fidélité (niveaux + récompenses) | Responsable |
| `GET /v1/strategique/fidelite/clients` | B · Niveau de fidélité par client | Responsable |
| `GET /v1/strategique/fidelite/clients/{id}` | B · Détail fidélité d'un client | Responsable |
| `GET /v1/strategique/reporting/synthese` | D · Reporting + reco IA | CA + Responsable |
| `GET /v1/operationnel/commerciaux/performance` | A · Perf. commerciaux | Responsable |
| `GET /v1/operationnel/campagnes/evaluation` | B · Éval. campagnes (CPL, conversion) | Responsable |
| `GET /v1/alertes` | Zones de danger (filtré par rôle) | CA + Responsable |
| `GET /v1/recommandations` | Recommandations IA | CA + Responsable |

## Activer Gemini

Renseigne `GEMINI_API_KEY` dans `.env`. Sans clé, les recommandations sont générées
par un moteur de règles déterministe (`source = "regles"`) — toujours fonctionnel.
Avec clé, elles sont rédigées par Gemini à partir des KPIs déjà calculés
(`source = "gemini"`). Le LLM n'invente aucun chiffre.

## Brancher le vrai Data Warehouse

Le mode sample lit `app/data/source.py`. En production, réimplémente cette seule
couche sur le DW (SQL/lecture seule) : les services et endpoints ne changent pas.

## Architecture interne

```
app/
├─ core/        config + sécurité (JWT, RBAC)
├─ data/        accès données (sample = fichiers ; prod = DW)  + samples/
├─ schemas/     contrats de réponse (Pydantic)
├─ services/    logique métier par module
├─ ml/          modèle de churn (entraînement + scoring)  + artifacts/
├─ llm/         client Gemini + recommandations (repli par règles)
└─ api/v1/      endpoints (strategique/ + operationnel/ + transverse)
```
