# Roadmap: ArxHub

## Architecture & Stack Technique
- **Backend** : FastAPI, Python 3.11+, Polars, Pydantic, HTTPX, OpenAI/Anthropic.
- **Frontend** : Next.js 14+ (App Router), TypeScript, Tailwind CSS, Lucide React (Icônes).
- **Stockage** : Fichiers locaux `.parquet` (lus/écrits via Polars pour la vitesse), `favorites.json`.

---

## Étape 1 : Initialisation & Configuration de base
**Objectif :** Générer l'arborescence du projet, configurer les fichiers de dépendances et l'architecture "monorepo" (`frontend/`, `backend/`).
- [ ] **Tâches** :
  - Création de la structure et séparation claire : `/backend`, `/frontend`.
  - Backend : Définition des dépendances dans un `requirements.txt` (FastAPI, uvicorn, polars, pydantic, httpx, openai, pytest).
  - Frontend : Initialisation minimaliste du projet via une commande `create-next-app` (--typescript --tailwind --eslint) et ajustement du `package.json`.
- [ ] **Tests associés** :
  - *Backend* : `test_imports.py` : Test unitaire d'import pur pour vérifier que l'environnement virtuel accepte Polars, FastAPI et Pydantic sans erreur.
  - *Frontend* : Lancement du serveur Next de base (et/ou simple test de rendu sur l'échafaudage React) avec vérification TS (`tsc --noEmit`).

## Étape 2 : Backend - Modèles Pydantic & Logique LLM (Module 1.1)
**Objectif :** Poser la base de la donnée (Objets stricts) et implémenter la brique d'IA structurée.
- [ ] **Tâches** :
  - Modèles Pydantic pour l'ingestion des sources Github (`GithubAuthor`, `Project`) et ArXiv (`Paper`, `Author`).
  - Modèle Pydantic strict pour la sortie du LLM : `implementation_score` (0-100), `compute_requirements`, `contribution_opportunity`.
  - Service `llm_scorer.py` interagissant avec l'API (OpenAI ou Anthropic) pour "scorer" les données selon la structure Pydantic.
- [ ] **Tests associés** :
  - *Backend* : `test_models.py` : Validation stricte des attributs Pydantic attendus (gestion des champs Null, typages).
  - *Backend* : `test_llm_scoring.py` : Test du service en mockant l'API Anthropic/OpenAI, pour s'assurer que sa sortie est correctement transformée en objet python valide.

## Étape 3 : Backend - Script Worker & Stockage Polars (Module 1.2)
**Objectif :** Scraper en arrière-plan et écrire directement les données analysées sous format Parquet compressé en exploitant Polars.
- [ ] **Tâches** :
  - Orchestrateur asynchrone `worker.py` appellant via HTTPX les APIs Github (utilisateurs cibles) et ArXiv (mots-clé / équipes de recherche).
  - Couplage de l'ingestion à la fonction LLM pour le scoring à la volée.
  - Enregistrement des données filtrées en `projects.parquet` et `papers.parquet` via Polars (pour une lecture instantanée future).
- [ ] **Tests associés** :
  - *Backend* : `test_worker_parsers.py` : Mock HTTPX des réponses Arxiv XML et de l'API Github JSON, vérification du mapping dans les Pydantic Models sans taper de vrais services tiers.
  - *Backend* : `test_polars_storage.py` : Test d'écriture et de lecture atomique sur un DataFrame simulé, validation que les types d'un fichier .parquet correspondent en mémoire Polars.

## Étape 4 : Backend - API FASTAPI REST (Module 2)
**Objectif :** Créer le serveur et les endpoints REST qui seront consommés par la web application.
- [ ] **Tâches** :
  - Initiation de l'App FastAPI et configuration de CORS.
  - `GET /api/projects` : Ouverture performante du `.parquet` Github via Polars, tri/filtrage (vélocité), et réponse JSON optimisée.
  - `GET /api/papers` : Ouverture via Polars du `.parquet` papers, filtrage (sans code existant + haut score LLM).
  - `POST / GET /api/favorites` : Endpoint de persistance pour les favoris de l'utilisateur (via dict ou append dans un `favorites.json`).
- [ ] **Tests associés** :
  - *Backend* : `test_fastapi_endpoints.py` : Tests d'intégration via `fastapi.testclient.TestClient`. Requêtage des endpoints afin de confirmer la conformité du payload de sortie et du code 200 HTTP, en stubbant la fonction de lecture Polars.

## Étape 5 : Frontend - Intégration Socle et Fetching (Module 3.1)
**Objectif :** Démarrer le projet React avec un système de data-fetching moderne et un layout principal léché.
- [ ] **Tâches** :
  - Mise en place de `SWR` ou `React Query` (`@tanstack/react-query`) pour gérer le caching et la réactivité des appels API FastAPI.
  - Implémentation du `DashboardLayout` : Création de la sidebar avec `Lucide React` (Icones) et du style global "Modern web / Wow effect" (Dark mode, dégradés légers, glassmorphism).
  - Création des Skeletons de chargement pour les futurs composants.
- [ ] **Tests associés** :
  - *Frontend* : `dashboard_layout.test.tsx` : S'assurer du bon montage côté client de la Sidebar, et de sa réactivité sur le state local du menu étendu/replié.

## Étape 6 : Frontend - Page "Radar" Github (Module 3.2)
**Objectif :** Exploiter la puissance de la donnée structurée de projets IA via une interface Data-Table performante.
- [ ] **Tâches** :
  - Fetch dynamique via `/api/projects`.
  - Intégration de `@tanstack/react-table` (TanStack Table) pour afficher les Github repos émergents.
  - Interface riche avec tri sur la vélocité, état actif par défaut, badges pour "Good first issues".
- [ ] **Tests associés** :
  - *Frontend* : `radar_page.test.tsx` : Component Test (DOM React) d'une payload `/api/projects` mockée. Valider l'apparition de la data dans le rendu de la Table TanStack et de ses interactivités de tris.

## Étape 7 : Frontend - Page "Atelier" ArXiv (Module 3.3)
**Objectif :** Interface visuelle d'inspiration sous forme de grille de cartes de papiers de recherche AI.
- [ ] **Tâches** :
  - Fetch dynamique via `/api/papers`.
  - Implémenter un Layout CSS Grid (Responsive) avec des Cards au look haut-de-gamme.
  - Mettre en exergue visuel le `implementation_score` du LLM (avec jauge colorimetrique, ex: Rouge à Vert) et résumé IA condensé.
- [ ] **Tests associés** :
  - *Frontend* : `atelier_page.test.tsx` : Test structurel des Cards affichées. S'assurer de l'arrondi, du rendu du score du composant jauge et de sa couleur appliquée en fonction de limites fixées au test.

## Étape 8 : Finalisation - Interactions et Polishing SEO
**Objectif :** Rajouter les touches finales de produit fonctionnel (favoris et standard Web).
- [ ] **Tâches** :
  - Connecter les boutons "Étoile/Favoris" des tables et des cartes sur la mutation `POST /api/favorites`, avec actualisation optimiste de l'UI.
  - Appliquer les Title Tags et Descriptions Meta SEO sur toutes les pages de l'App Router.
  - Vérifier l'intégration du "Wow effect" demandé : micro-animations au Hover sur la grille et éléments harmonieux.
- [ ] **Tests associés** :
  - *Frontend* : `favorites_integration.test.tsx` : Test d'interaction complet validant que cliquer sur "Favori" invoque la mutation SWR/React Query attendue vers le mockup backend, changeant l'état local SVG (filled star).
