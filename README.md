# Floussi

Plateforme de gestion financière intelligente pour étudiants, particuliers et petites entreprises ou freelances.
Elle transforme vos opérations en indicateurs clairs, prévisions, alertes, simulations de scénarios et
recommandations, avec un assistant IA. **Tous les montants sont en dirhams (MAD).**

> Floussi est le nom commercial. Certains identifiants internes (`smartbudget.db`,
> `SMARTBUDGET_DB_PATH`, adresses de démonstration) sont conservés pour compatibilité.

## Fonctionnalités

- **Vue d'ensemble** : revenus, dépenses, solde actuel, solde prévisionnel, alertes et recommandations.
- **Transactions** : ajout, modification, suppression (avec confirmation), recherche, filtres par période, type et catégorie.
- **Budgets** : limite mensuelle par catégorie, taux de consommation, dépassements, suggestions.
- **Prévisions** : projection du solde à 30, 60 ou 90 jours, opérations planifiées, trésorerie professionnelle.
- **Simulateur** : achat, revenu, réduction de dépenses, décalage d'encaissement, paiement fournisseur. Lecture seule.
- **Objectifs** : montant cible, épargne déjà réalisée, échéance, épargne mensuelle nécessaire.
- **Assistant IA** : questions en français à l'écrit ou à la voix (microphone + transcription Gemini), réponses
  fondées sur des calculs Python. Il est disponible dans une **bulle flottante avec la mascotte sur toutes les
  pages**, en plus de sa page dédiée. Il peut rechercher sur le web des prix indicatifs ou des
  informations générales (actualités, définitions), citer ses sources et afficher des photos
  réelles de produits trouvées sur le web, avec un lien vers leur page d'origine.
  Mode démonstration sans clé API.
- **Floussi Card (carte interne / e-wallet)** : ce n'est **pas une carte bancaire**. Chaque utilisateur reçoit
  un matricule unique avec son prénom et son nom. La carte est valable **5 ans**, la première émission est
  **offerte**, puis des frais de tenue simulés de **5 MAD/mois** s'appliquent. Recharge **PayPal simulée**,
  achats dans une boutique interne fictive, gel temporaire et historique du solde interne. Aucune donnée
  bancaire n'est demandée.
- **Offres Free / Premium** : les fonctions de base restent gratuites ; l'assistant IA Free est limité à
  5 questions par mois ; les prévisions 60/90 jours, le simulateur, l'IA illimitée et la personnalisation du
  design de la carte sont réservés à Premium. Aucun paiement réel n'est traité. Une page **Offres** compare
  les deux niveaux.
- **Mentions légales** : éditeur, offres, données personnelles, assistant IA, carte, Shop, Invest, rôles des
  partenaires et limites du service (document provisoire).
- **Identité** : palette officielle (vert pétrole, sauge, ivoire, terracotta, or doux, charbon), thème clair,
  aperçu de thème sombre et mascotte « Flo » avec six expressions.
- **Paramètres** : profil, offre, mot de passe, export CSV, suppression des données.

## Offres

| Fonction | Free | Premium |
|---|---|---|
| Tableau de bord, transactions, budgets, objectifs | Oui | Oui |
| Prévision à 30 jours et opérations planifiées | Oui | Oui |
| Prévisions à 60 et 90 jours | Non | Oui |
| Simulateur de scénarios | Non | Oui |
| Assistant IA | 5 questions / mois | Illimité |
| Carte interne Floussi (e-wallet) | Création, solde et recharge simulée | Personnalisation du design |
| Export des données | Oui | Oui |

Les comptes de démonstration bénéficient de toutes les fonctions. L'offre Premium est **en préparation** :
aucun prix, aucun paiement et aucune donnée bancaire ne sont demandés dans cette version.

## Installation

Prérequis : Python 3.10 ou plus récent.

```bash
python -m venv .venv
.venv\Scripts\activate            # Windows
# source .venv/bin/activate       # macOS / Linux
pip install -r requirements.txt
```

## Configuration

```bash
copy .env.example .env            # Windows
# cp .env.example .env            # macOS / Linux
```

Renseignez `GEMINI_API_KEY` dans `.env` pour activer l'assistant IA et la transcription vocale.
Vous pouvez aussi saisir une clé Gemini **pour la session uniquement** dans la page **Paramètres** :
elle n'est jamais écrite sur le disque. Sans clé, l'application fonctionne entièrement ; l'assistant
passe en **mode démonstration** (réponses calculées localement, clairement signalées).

| Variable | Rôle | Défaut |
|---|---|---|
| `AI_PROVIDER` | `auto`, `gemini` ou `anthropic` | `auto` |
| `GEMINI_API_KEY` | Clé API Gemini (recommandée) | vide |
| `GEMINI_MODEL` | Modèle Gemini | `gemini-4-hydrogen` |
| `GEMINI_FALLBACK_MODEL` | Modèle de secours si le principal est saturé | `gemini-3.5-flash` |
| `ANTHROPIC_API_KEY` | Clé API Anthropic (facultative) | vide |
| `ANTHROPIC_MODEL` | Modèle Anthropic | `claude-sonnet-4-5` |
| `AI_TIMEOUT_SECONDS` | Délai maximal d'attente de l'API | `90` |
| `WEB_SEARCH_TIMEOUT_SECONDS` | Délai maximal de la recherche web de prix | `8` |
| `FLOUSSI_DB_PATH` | Emplacement de la base SQLite (prioritaire) | `data/smartbudget.db` |
| `SMARTBUDGET_DB_PATH` | Ancien nom, encore accepté | `data/smartbudget.db` |

## Lancement

```bash
streamlit run app.py
```

L'application s'ouvre sur `http://localhost:8501`. La base SQLite et ses tables sont créées automatiquement.

Pour essayer l'application sans rien saisir, ouvrez l'onglet **Démonstration** et choisissez un profil.
Les données de démonstration sont **fictives** et signalées dans l'interface.

## Déploiement sur Streamlit Community Cloud

1. Le code doit être poussé sur GitHub (branche `main`, point d'entrée `app.py`, `requirements.txt` présent).
2. Ouvrez [share.streamlit.io](https://share.streamlit.io), cliquez sur **New app**, choisissez le dépôt,
   la branche `main` et le fichier principal `app.py`.
3. Dans **Advanced settings → Secrets**, collez vos secrets au format TOML :

   ```toml
   GEMINI_API_KEY = "votre_cle_gemini"
   GEMINI_MODEL = "gemini-4-hydrogen"
   GEMINI_FALLBACK_MODEL = "gemini-3.5-flash"
   AI_PROVIDER = "auto"
   ```

4. Cliquez sur **Deploy**. Les secrets sont lus via `st.secrets` puis exposés à la configuration de
   l'application (`components/runtime_secrets.py`). Ils ne sont **jamais** écrits dans le dépôt.

> **Données** : le système de fichiers de Streamlit Cloud est éphémère. La base SQLite (`data/smartbudget.db`)
> est recréée à chaque redémarrage ou redéploiement : les comptes créés en ligne ne persistent pas.
> Utilisez les comptes de démonstration pour une présentation publique.

## Tests

```bash
pytest
```

Les tests couvrent : montants et formats MAD, soldes, périodes, catégories, budgets, objectifs, prévisions,
trésorerie professionnelle, simulations sans modification des données, isolation entre utilisateurs,
contraintes SQL, hachage des mots de passe, comportement de l'assistant (outils autorisés, erreurs API),
offres Free/Premium, quota IA mensuel et migration de schéma, designs et absence de données bancaires dans la
maquette de carte, palette et contrastes WCAG, expressions de la mascotte, mentions légales.

## Structure du projet

```
app.py                  Point d'entrée : connexion, navigation
assets/favicon.png      Icône de l'application
pages/                  Une page par section (dashboard, transactions, budgets, forecasts,
                        goals, ai_assistant, card, plans, settings, legal)
services/
  money.py              Montants en centimes, parsing et formatage MAD
  finance_engine.py     Calculs purs : soldes, périodes, catégories, budgets, objectifs, validations
  forecasting.py        Prévisions, trésorerie, simulations (lecture seule)
  analytics.py          Alertes et recommandations
  ai_agent.py           Assistant : outils Python autorisés, recherche web (prix et infos), mode démonstration
  llm_client.py         Clients HTTP Gemini et Anthropic, transcription audio, erreurs traduites
  voice.py              Transcription vocale via Gemini
  web_search.py         Recherche web de prix (DuckDuckGo HTML) et photos réelles (Bing Images), lecture seule
  auth.py               Comptes, hachage PBKDF2, comptes de démonstration
  categories.py         Catégories par profil
  plans.py              Offres Free/Premium et droits d'accès
  floussi_card.py       Carte interne : matricule, validité, frais, catalogue de la boutique
  legal.py              Chargement et vérification des mentions légales
  models.py, config.py, formatting.py
database/
  schema.sql            Tables, contraintes, index
  connection.py         Connexion SQLite, initialisation automatique et migrations
  repositories.py       Requêtes paramétrées, filtrées par user_id
  demo_data.py          Génération déterministe des données de démonstration
components/
  theme.py              CSS des thèmes clair et sombre, composants visuels
  tokens.py             Jetons de design (palette officielle, espaces, rayons, contrastes)
  mascot.py             Mascotte Flo : carte bleue cartoon, six expressions
  assistant_chat.py     Logique partagée de l'assistant (messages, quota, voix)
  floating_assistant.py Bulle mascotte fixe, présente sur toutes les pages
  paywall.py            Badges d'offre et barrières Premium
  auth_view.py, sidebar.py, metric_cards.py, charts.py, widgets.py, transaction_form.py
tests/                  Tests automatisés (pytest)
docs/hypotheses_previsions.md   Hypothèses des prévisions et des simulations
docs/mentions_legales.md        Mentions légales provisoires (à valider par un juriste)
```

## Sécurité et limites du prototype

- Les mots de passe sont hachés (PBKDF2-HMAC-SHA256, 310 000 itérations, sel aléatoire). Ils ne sont jamais stockés en clair.
- Chaque requête sur des données utilisateur filtre par `user_id`. Des tests vérifient l'isolation.
- Les requêtes SQL sont paramétrées. Les contraintes `CHECK` empêchent les montants nuls ou négatifs.
- La clé API n'est jamais affichée ni journalisée.
- L'assistant ne peut ni virer, ni payer, ni modifier de données. Ses outils sont en lecture seule.
  La recherche web de prix est en lecture seule et ses résultats sont traités comme des données non fiables.
  Les photos de produits proviennent d'une recherche d'images web (Bing Images) et renvoient vers leur page source ; à défaut, des photos libres (Openverse) sont utilisées avec leur attribution.
- Le quota IA Free est stocké dans une table séparée de l'historique : effacer la conversation ne le réinitialise pas.
- La Floussi Card est une **carte interne** (e-wallet), pas une carte bancaire : aucun numéro complet, CVV,
  PIN ou IBAN n'est demandé ni stocké. Les recharges PayPal, les achats et les frais de 5 MAD/mois sont
  **simulés** et signalés comme tels.
- Les enregistrements vocaux ne sont pas conservés : ils sont transcrits à la demande puis oubliés.
- Les mentions légales sont provisoires et contiennent des champs `[À COMPLÉTER]` à faire valider.

**Avant tout déploiement public**, il faudra au minimum :
- ajouter une limitation des tentatives de connexion et une gestion des sessions côté serveur ;
- servir l'application en HTTPS et protéger la base (ou migrer vers PostgreSQL) ;
- remplacer les comptes de démonstration accessibles sans mot de passe par un environnement séparé ;
- ajouter une politique de sauvegarde, de journalisation et de conformité aux règles de protection des données personnelles ;
- faire relire les calculs et les textes juridiques (ce logiciel n'est pas un conseil financier) ;
- valider les mentions légales, la politique de confidentialité et les droits CNDP avec un juriste ;
- conclure un partenariat avec un établissement de paiement agréé avant toute émission de carte réelle.

## Documentation

Les hypothèses des prévisions et des simulations sont détaillées dans [docs/hypotheses_previsions.md](docs/hypotheses_previsions.md).
Les mentions légales provisoires sont dans [docs/mentions_legales.md](docs/mentions_legales.md) et sont affichées
dans la page **Mentions légales** de l'application.
