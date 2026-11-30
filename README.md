# AfriMarket — Analyse Stratégique des Données Commerciales

Analyse Data Analyst complète pour AfriMarket, entreprise e-commerce panafricaine (Électronique, Mode, Beauté, Maison), sur 6 mois d'activité (juillet–décembre 2025). Le projet couvre l'audit des données, le nettoyage, le feature engineering, l'analyse business et la production de livrables prêts pour la direction (notebook, résumé exécutif, dashboard interactif, présentation PowerPoint, rapport PDF).

**▶ [Voir le dashboard interactif en ligne](https://projet-analyse-commerciale.streamlit.app/)** — application Streamlit, filtres par ville, catégorie, canal marketing, statut et période.

## Résultats clés

| Indicateur | Valeur |
|---|---|
| Chiffre d'affaires total | 2 496 812 $ |
| Profit net estimé | 396 354 $ |
| Panier moyen | 270,89 $ |
| Taux d'annulation | 1,9 % |
| Taux de retour | 8,1 % |

- **Électronique** génère 73 % du CA mais affiche le taux de retour le plus élevé (15,3 %, ~2x la moyenne) → catégorie prioritaire à auditer.
- **Douala** a un taux d'annulation de 12,9 % contre ~0 % ailleurs → anomalie opérationnelle isolée à corriger avant d'y investir.
- **Email** a le meilleur ROI marketing (≈224x) ; **Instagram Ads** consomme le plus gros budget pour le ROI le plus faible des canaux à volume.
- **31,5 %** des clients génèrent 80 % du CA (Pareto) ; 74 % de clients sont récurrents.

Le détail de chaque constat, avec justification chiffrée, est dans le notebook, le résumé exécutif, la présentation et le rapport PDF.

## Structure du projet

```
├── afrimarket_dataset_senior.csv       # Données brutes (source Google Sheets)
├── df_clean.csv                        # Données nettoyées + enrichies (généré par le notebook)
│
├── analyse_afrimarket.ipynb            # Notebook d'analyse complet (audit → cleaning → feature eng. → analyses)
├── build_notebook.py                   # Génère analyse_afrimarket.ipynb
├── patch_notebook.py                   # Insère les chiffres calculés dans les cellules markdown du notebook
│
├── dashboard.py                        # Dashboard interactif Streamlit
├── requirements.txt                    # Dépendances pour déployer dashboard.py (Streamlit Cloud ou local)
│
├── Resume_Executif_AfriMarket.docx     # Résumé exécutif (5 pages max), format Word
├── build_resume_executif.py            # Génère le résumé exécutif
│
├── Presentation_AfriMarket.pptx        # Présentation PowerPoint pour la direction (12 slides)
├── build_pptx.py                       # Génère la présentation
│
├── Rapport_AfriMarket.pdf              # Rapport d'analyse complet, format PDF
├── build_pdf.py                        # Génère le rapport PDF
│
├── brand.py                            # Charte graphique (couleurs) partagée par le PPTX et le PDF
├── build_brand_charts.py               # Génère les graphiques aux couleurs de la marque (charts_brand/)
├── charts_brand/                       # Graphiques brandés utilisés dans le PPTX et le PDF
│
├── assets/
│   ├── logo_afrimarket.png             # Logo (fond transparent)
│   ├── logo_afrimarket_fond_blanc.png  # Logo (fond blanc)
│   └── build_logo.py                   # Génère le logo
│
├── fig_*.png                           # Graphiques générés directement par le notebook (matplotlib/seaborn)
│
└── Python - Analyse AfriMarket.docx    # Énoncé original du projet
```

## Le pipeline de données

```
afrimarket_dataset_senior.csv
        │
        ▼
analyse_afrimarket.ipynb   (audit → nettoyage → feature engineering → analyses)
        │
        ▼
   df_clean.csv
        │
        ├──► dashboard.py            (Streamlit, filtres interactifs)
        └──► build_brand_charts.py   (graphiques brandés)
                    │
                    ├──► build_pptx.py  ──► Presentation_AfriMarket.pptx
                    └──► build_pdf.py   ──► Rapport_AfriMarket.pdf
```

Si `afrimarket_dataset_senior.csv` change, ré-exécuter dans cet ordre : le notebook, puis `build_brand_charts.py`, puis `build_pptx.py` et `build_pdf.py`. Les chiffres codés en dur dans `patch_notebook.py`, `build_resume_executif.py`, `build_pptx.py` et `build_pdf.py` (issus de l'exécution initiale) devront alors être recalculés et mis à jour à la main.

## Qualité des données et nettoyage

Le fichier brut (10 100 commandes) contenait plusieurs anomalies, corrigées dans `df_clean` :

| Problème | Ampleur | Traitement |
|---|---|---|
| Doublons stricts (`id_commande`) | 100 lignes | Supprimées |
| Ville mal orthographiée (« Kinshassa ») | 605 lignes | Corrigée en « Kinshasa » |
| Catégorie corrompue (« electronique » couvrant en réalité les 4 catégories) | 606 lignes | Reconstruite à partir du nom de produit (fiable à 100 %) |
| Prix négatifs — valeur sentinelle exacte `-50` | 610 lignes | Traitée comme manquante, imputée par la médiane de la catégorie |
| Prix négatifs — autres valeurs | 22 lignes | Corrigées par valeur absolue |
| Remises négatives | 614 lignes | Corrigées par valeur absolue |
| Quantités nulles | 608 lignes | Supprimées (vente non reconstructible) |
| Casse incohérente du statut de commande | — | Uniformisée |

Résultat : **9 390 commandes exploitables**, enrichies des variables `chiffre_affaires`, `marge_brute`, `profit_net`, `mois`, `indicateur_retour`, `nombre_commandes_par_client`, `valeur_vie_client`.

**Hypothèse business** : le dataset ne fournissant pas de coût d'achat (COGS), la marge brute est estimée avec des taux assumés par catégorie (Électronique 15 %, Mode 45 %, Beauté 50 %, Maison 30 %), cohérents avec les standards du e-commerce.

## Installation

Le projet nécessite Python 3.12+.

```bash
pip install -r requirements.txt
```

`requirements.txt` couvre les dépendances du dashboard (`streamlit`, `pandas`, `numpy`, `plotly`). Pour régénérer les autres livrables (notebook, PPTX, PDF, graphiques, logo), installer en plus :

```bash
pip install jupyter nbformat matplotlib seaborn python-pptx reportlab python-docx Pillow
```

## Utilisation

### Consulter l'analyse

Ouvrir `analyse_afrimarket.ipynb` dans Jupyter ou VS Code. Le notebook est déjà exécuté (sorties et graphiques inclus) — aucune ré-exécution n'est nécessaire pour le consulter.

### Lancer le dashboard interactif

```bash
streamlit run dashboard.py
```

Le dashboard lit `df_clean.csv` et propose des filtres (ville, catégorie, canal marketing, statut, période) sur quatre onglets : Catégories, Villes, Marketing, Clients.

### Déployer sur Streamlit Community Cloud

Le dashboard est déployé ici : https://projet-analyse-commerciale.streamlit.app/

1. Pousser le dépôt (au minimum `dashboard.py`, `requirements.txt` et `df_clean.csv`) sur GitHub.
2. Sur [share.streamlit.io](https://share.streamlit.io), créer une nouvelle app en pointant sur `dashboard.py`.
3. Streamlit installe automatiquement les dépendances listées dans `requirements.txt`.

### Régénérer un livrable

Chaque livrable a son script générateur, exécutable indépendamment depuis la racine du projet :

```bash
python build_notebook.py          # reconstruit analyse_afrimarket.ipynb (cellules, sans exécuter)
jupyter nbconvert --to notebook --execute --inplace analyse_afrimarket.ipynb   # exécute le notebook
python patch_notebook.py          # insère les constats chiffrés dans les cellules markdown
python build_brand_charts.py      # régénère les graphiques brandés (charts_brand/)
python build_resume_executif.py   # régénère Resume_Executif_AfriMarket.docx
python build_pptx.py              # régénère Presentation_AfriMarket.pptx
python build_pdf.py               # régénère Rapport_AfriMarket.pdf
```

## Charte graphique

Définie dans `brand.py` et illustrée par `assets/logo_afrimarket.png` :

| Couleur | Hex | Usage |
|---|---|---|
| Navy | `#1A205A` | Couleur principale (titres, fonds) |
| Cyan | `#21ACE3` | Accent |
| Navy foncé | `#0E143C` | Liserés, profondeur |
| Gris clair | `#F4F6FA` | Fonds de section |
| Rouge alerte | `#C62828` | Points de vigilance (ex. anomalie Douala) |

> **Note sur le logo** : le fichier original n'ayant pas pu être récupéré (image collée en pièce jointe de conversation, non sauvegardée sur disque), le logo a été recréé par code (`assets/build_logo.py`) à partir de sa description visuelle. Pour utiliser le fichier officiel, remplacer `assets/logo_afrimarket.png` par l'original puis relancer `build_pptx.py` et `build_pdf.py` — aucune autre modification n'est nécessaire.

## Livrables — récapitulatif

| Demandé dans l'énoncé | Fichier |
|---|---|
| Notebook propre et commenté | `analyse_afrimarket.ipynb` |
| Résumé exécutif (5 pages max) | `Resume_Executif_AfriMarket.docx` |
| Dashboard interactif Streamlit | `dashboard.py` |
| 5 recommandations stratégiques | Notebook (section 5), résumé exécutif, présentation, rapport PDF |
| Conclusion business orientée action | Notebook, résumé exécutif, présentation, rapport PDF |
| Présentation à la direction | `Presentation_AfriMarket.pptx` |
| Rapport complet | `Rapport_AfriMarket.pdf` |

## Les 5 recommandations stratégiques

1. Corriger la qualité de la donnée à la source (catégorie, prix sentinelle) via des contrôles de validation à la saisie.
2. Réallouer le budget marketing vers Email et Google Ads (meilleur ROI) et optimiser le ciblage d'Instagram Ads.
3. Auditer en priorité la qualité produit de l'Électronique (73 % du CA, taux de retour double de la moyenne).
4. Enquêter sur l'anomalie logistique de Douala avant d'y investir davantage ; consolider Kinshasa, Abidjan et Dakar.
5. Lancer un programme de fidélisation ciblé sur le segment « Argent » et relancer les clients à commande unique.
