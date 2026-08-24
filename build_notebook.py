"""Génère le notebook Jupyter d'analyse AfriMarket (nbformat) puis il est exécuté via nbconvert."""
import nbformat as nbf

nb = nbf.v4.new_notebook()
cells = []

def md(text):
    cells.append(nbf.v4.new_markdown_cell(text))

def code(text):
    cells.append(nbf.v4.new_code_cell(text))

# ---------------------------------------------------------------- Titre
md("""# Projet Python — Analyse des Données AfriMarket

**Entreprise :** AfriMarket — e-commerce panafricain (Électronique, Mode, Beauté, Maison)
**Rôle :** Data Analyst
**Période analysée :** 6 mois d'activité commerciale (juillet à décembre 2025)

**Objectif :** produire une analyse stratégique complète permettant à la direction de prendre des décisions business sur la performance globale, les catégories, les villes, le marketing et les clients.
""")

# ---------------------------------------------------------------- Imports
code("""import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
import plotly.express as px
import plotly.io as pio

pd.set_option('display.max_columns', None)
pd.set_option('display.float_format', lambda x: f'{x:,.2f}')
sns.set_theme(style="whitegrid", palette="deep")
plt.rcParams['figure.figsize'] = (10, 5)
pio.renderers.default = "notebook"

RAW_PATH = "afrimarket_dataset_senior.csv"
""")

# ================================================================ 1. AUDIT
md("## 1. Audit & Compréhension des données")

code("""df = pd.read_csv(RAW_PATH)
print("Dimensions :", df.shape)
df.head()
""")

code("""df.info()
""")

md("### 1.1 Types de données")
code("""df.dtypes
""")

md("### 1.2 Valeurs manquantes")
code("""missing = df.isna().sum()
missing[missing > 0] if missing.sum() > 0 else print("Aucune valeur manquante (NaN) détectée au sens strict de pandas.")
""")

md("""### 1.3 Doublons

On vérifie les doublons stricts (ligne entière identique) ainsi que les doublons sur la clé métier `id_commande`.""")
code("""dupes_full = df.duplicated().sum()
dupes_id = df.duplicated(subset=['id_commande']).sum()
print(f"Doublons (ligne entière) : {dupes_full}")
print(f"Doublons (id_commande)   : {dupes_id}")
""")

md("### 1.4 Valeurs aberrantes et incohérences")

code("""# Villes
print("--- Villes ---")
print(df['ville'].value_counts())
""")

code("""# Catégories
print("--- Catégories ---")
print(df['categorie'].value_counts())
""")

code("""# Statuts de commande
print("--- Statuts de commande ---")
print(df['statut_commande'].value_counts())
""")

code("""# Prix unitaire : sentinelles et valeurs négatives
print("Prix négatifs :", (df['prix_unitaire'] < 0).sum())
print("Dont exactement -50.00 (valeur sentinelle probable) :", (df['prix_unitaire'] == -50).sum())
df['prix_unitaire'].describe()
""")

code("""# Quantité et remise
print("Quantités = 0 :", (df['quantite'] == 0).sum())
print("Remises négatives :", (df['remise'] < 0).sum())
df[['quantite', 'remise']].describe()
""")

code("""# Cohérence catégorie <-> nom du produit
df['_prefixe_produit'] = df['nom_produit'].str.extract(r'Produit_([A-Za-zÀ-ÿ]+)_')
incoherent = df[df['categorie'].str.lower() != df['_prefixe_produit'].str.lower()]
print("Lignes où la catégorie déclarée ne correspond pas au produit :", len(incoherent))
print(incoherent['categorie'].value_counts())
""")

md("""### 1.5 Résumé d'audit

L'audit du fichier `afrimarket_dataset_senior.csv` (10 100 lignes, 14 colonnes) met en évidence les problèmes suivants :

1. **Doublons** : 100 commandes strictement dupliquées (même `id_commande`), à supprimer.
2. **Villes mal orthographiées** : `Kinshassa` (605 occurrences) est une variante erronée de `Kinshasa`. 9 valeurs distinctes au lieu de 8 villes réelles.
3. **Catégorie corrompue** : la valeur `electronique` (minuscule, 606 lignes) ne correspond pas à une simple faute de casse — en réalité ces lignes couvrent les 4 catégories (vérifié via le préfixe du `nom_produit`). Le champ `categorie` n'est donc pas fiable pour ces lignes : on reconstruit la catégorie réelle à partir de `nom_produit`, une source fiable à 100 %.
4. **Prix aberrants** : 632 prix négatifs, dont 610 valeurs exactement égales à `-50.00` — une valeur sentinelle d'erreur de saisie/capteur, à traiter comme donnée manquante et à imputer. Les 22 restantes sont de petites valeurs négatives (erreur de signe), à corriger par valeur absolue.
5. **Remises négatives** : 614 lignes avec une remise négative (entre -0.10 et 0), incohérente avec le reste de la distribution (0 à 0.30) — erreur de signe, à corriger par valeur absolue.
6. **Quantités nulles** : 608 commandes avec `quantite = 0`, ce qui ne peut pas générer de chiffre d'affaires réel — à traiter.
7. **Statuts de commande** : casse incohérente (`retournée` en minuscule vs `Livrée`/`Annulée` avec majuscule) — à uniformiser.
8. **Dates** : déjà au format `YYYY-MM-DD` sur 100 % des lignes (aucune correction de format nécessaire), mais à convertir en type `datetime`.

Ces problèmes sont traités un par un dans la section Data Cleaning ci-dessous, afin de produire un jeu de données propre `df_clean`.
""")

# ================================================================ 2. CLEANING
md("## 2. Data Cleaning")

code("""df_clean = df.copy()
print("Lignes avant nettoyage :", len(df_clean))
""")

md("### 2.1 Suppression des doublons")
code("""df_clean = df_clean.drop_duplicates(subset=['id_commande'], keep='first')
print("Lignes après suppression des doublons :", len(df_clean))
""")

md("### 2.2 Standardisation des dates")
code("""df_clean['date_commande'] = pd.to_datetime(df_clean['date_commande'], format='%Y-%m-%d', errors='coerce')
print("Dates non convertibles :", df_clean['date_commande'].isna().sum())
print("Période couverte :", df_clean['date_commande'].min().date(), "->", df_clean['date_commande'].max().date())
""")

md("### 2.3 Correction des villes mal orthographiées")
code("""df_clean['ville'] = df_clean['ville'].replace({'Kinshassa': 'Kinshasa'})
df_clean['ville'].value_counts()
""")

md("""### 2.4 Reconstruction fiable de la catégorie

Plutôt que de corriger uniquement la casse de `categorie` (ce qui laisserait les lignes `electronique` mal classées, cf. audit), on reconstruit la catégorie à partir du préfixe de `nom_produit`, qui est cohérent à 100 % pour toutes les lignes non corrompues.""")
code("""df_clean['categorie'] = df_clean['nom_produit'].str.extract(r'Produit_([A-Za-zÀ-ÿ]+)_')[0]
df_clean['categorie'].value_counts()
""")

md("### 2.5 Correction des remises négatives")
code("""neg_remise = (df_clean['remise'] < 0).sum()
df_clean['remise'] = df_clean['remise'].abs()
print(f"{neg_remise} remises négatives corrigées (valeur absolue).")
df_clean['remise'].describe()
""")

md("""### 2.6 Correction des prix aberrants

- Les valeurs exactement égales à `-50.00` sont traitées comme des données manquantes et imputées par la **médiane de leur catégorie réelle**.
- Les autres valeurs négatives (erreurs de signe) sont corrigées par valeur absolue.""")
code("""sentinel_mask = df_clean['prix_unitaire'] == -50
other_neg_mask = (df_clean['prix_unitaire'] < 0) & (~sentinel_mask)

print("Valeurs sentinelles (-50) à imputer :", sentinel_mask.sum())
print("Autres valeurs négatives à corriger (abs) :", other_neg_mask.sum())

df_clean.loc[other_neg_mask, 'prix_unitaire'] = df_clean.loc[other_neg_mask, 'prix_unitaire'].abs()

df_clean.loc[sentinel_mask, 'prix_unitaire'] = np.nan
medianes_categorie = df_clean.groupby('categorie')['prix_unitaire'].transform('median')
df_clean['prix_unitaire'] = df_clean['prix_unitaire'].fillna(medianes_categorie)

print("Prix négatifs restants :", (df_clean['prix_unitaire'] < 0).sum())
df_clean['prix_unitaire'].describe()
""")

md("""### 2.7 Gestion des quantités nulles

Une commande avec `quantite = 0` ne peut pas correspondre à une vente réelle et sa quantité véritable ne peut pas être reconstruite de façon fiable. Ces lignes sont supprimées (≈6 % du volume) plutôt qu'imputées, pour ne pas fausser le chiffre d'affaires.""")
code("""before = len(df_clean)
df_clean = df_clean[df_clean['quantite'] > 0]
print(f"{before - len(df_clean)} lignes à quantité nulle supprimées.")
print("Lignes restantes :", len(df_clean))
""")

md("### 2.8 Uniformisation des statuts de commande")
code("""df_clean['statut_commande'] = df_clean['statut_commande'].str.strip().str.capitalize()
df_clean['statut_commande'].value_counts()
""")

md("### 2.9 Récapitulatif du nettoyage")
code("""df_clean = df_clean.drop(columns=['_prefixe_produit'], errors='ignore').reset_index(drop=True)
print("Lignes finales dans df_clean :", len(df_clean), "/ Lignes brutes :", len(df))
df_clean.head()
""")

# ================================================================ 3. FEATURE ENGINEERING
md("""## 3. Feature Engineering

**Hypothèses business documentées** (le dataset ne fournit pas de coût d'achat/COGS) :
- On applique un **taux de marge brute assumé par catégorie**, cohérent avec des standards du e-commerce : Électronique 15 %, Mode 45 %, Beauté 50 %, Maison 30 %.
- Le **profit net estimé** déduit de la marge brute les coûts logistiques (`cout_livraison`) et marketing (`cout_marketing`) déjà présents dans les données.
- Le **chiffre d'affaires** est calculé net de remise. Les commandes **Annulées** sont exclues du chiffre d'affaires réalisé (aucune vente effective) mais restent dans `df_clean` pour l'analyse des taux d'annulation.
""")

code("""TAUX_MARGE = {
    'Électronique': 0.15,
    'Mode': 0.45,
    'Beauté': 0.50,
    'Maison': 0.30,
}

df_clean['chiffre_affaires'] = df_clean['prix_unitaire'] * df_clean['quantite'] * (1 - df_clean['remise'])
df_clean.loc[df_clean['statut_commande'] == 'Annulée', 'chiffre_affaires'] = 0.0

df_clean['taux_marge'] = df_clean['categorie'].map(TAUX_MARGE)
df_clean['marge_brute'] = df_clean['chiffre_affaires'] * df_clean['taux_marge']
df_clean['profit_net'] = df_clean['marge_brute'] - df_clean['cout_livraison'] - df_clean['cout_marketing']
df_clean.loc[df_clean['statut_commande'] == 'Annulée', 'profit_net'] = -df_clean.loc[df_clean['statut_commande'] == 'Annulée', 'cout_marketing']

df_clean['mois'] = df_clean['date_commande'].dt.to_period('M').astype(str)
df_clean['indicateur_retour'] = (df_clean['statut_commande'] == 'Retournée').astype(int)

commandes_par_client = df_clean.groupby('id_client')['id_commande'].transform('count')
df_clean['nombre_commandes_par_client'] = commandes_par_client

clv_par_client = df_clean.groupby('id_client')['chiffre_affaires'].transform('sum')
df_clean['valeur_vie_client'] = clv_par_client

df_clean[['chiffre_affaires', 'marge_brute', 'profit_net', 'mois', 'indicateur_retour',
          'nombre_commandes_par_client', 'valeur_vie_client']].head()
""")

code("""# Sauvegarde du dataset propre et enrichi, utilisé ensuite par le dashboard Streamlit
df_clean.to_csv('df_clean.csv', index=False)
print("df_clean.csv sauvegardé —", df_clean.shape)
""")

# ================================================================ 4. ANALYSES
md("## 4. Analyses demandées")

md("### 4.1 Performance globale")
code("""df_valid = df_clean[df_clean['statut_commande'] != 'Annulée']

ca_total = df_clean['chiffre_affaires'].sum()
profit_net_total = df_clean['profit_net'].sum()
panier_moyen = df_valid['chiffre_affaires'].sum() / df_valid['id_commande'].nunique()
taux_annulation = (df_clean['statut_commande'] == 'Annulée').mean()
taux_retour = (df_clean['statut_commande'] == 'Retournée').mean()

print(f"CA total               : {ca_total:,.0f} $")
print(f"Profit net estimé      : {profit_net_total:,.0f} $")
print(f"Panier moyen           : {panier_moyen:,.2f} $")
print(f"Taux d'annulation      : {taux_annulation:.1%}")
print(f"Taux de retour         : {taux_retour:.1%}")
""")

code("""fig, ax = plt.subplots(1, 2, figsize=(12, 4.5))
df_clean['statut_commande'].value_counts().plot(kind='bar', ax=ax[0], color=['#2e7d32', '#c62828', '#f9a825'])
ax[0].set_title("Répartition des commandes par statut")
ax[0].set_ylabel("Nombre de commandes")

ca_mensuel = df_clean.groupby('mois')['chiffre_affaires'].sum().sort_index()
ca_mensuel.plot(kind='line', marker='o', ax=ax[1], color='#1565c0')
ax[1].set_title("Évolution mensuelle du chiffre d'affaires")
ax[1].set_ylabel("CA ($)")
plt.tight_layout()
plt.savefig('fig_performance_globale.png', dpi=120)
plt.show()
""")

md("### 4.2 Analyse par catégorie")
code("""cat_stats = df_clean.groupby('categorie').agg(
    ca=('chiffre_affaires', 'sum'),
    marge=('marge_brute', 'sum'),
    taux_retour=('indicateur_retour', 'mean'),
    nb_commandes=('id_commande', 'count')
).sort_values('ca', ascending=False)
cat_stats
""")

code("""fig, axes = plt.subplots(1, 3, figsize=(16, 4.5))
sns.barplot(x=cat_stats.index, y=cat_stats['ca'], ax=axes[0], hue=cat_stats.index, legend=False)
axes[0].set_title("CA par catégorie")
axes[0].set_ylabel("CA ($)")

sns.barplot(x=cat_stats.index, y=cat_stats['marge'], ax=axes[1], hue=cat_stats.index, legend=False)
axes[1].set_title("Marge brute par catégorie")
axes[1].set_ylabel("Marge ($)")

sns.barplot(x=cat_stats.index, y=cat_stats['taux_retour'] * 100, ax=axes[2], hue=cat_stats.index, legend=False)
axes[2].set_title("Taux de retour par catégorie (%)")
axes[2].set_ylabel("%")
plt.tight_layout()
plt.savefig('fig_categorie.png', dpi=120)
plt.show()
""")

code("""evol_cat = df_clean.groupby(['mois', 'categorie'])['chiffre_affaires'].sum().reset_index()
fig = px.line(evol_cat, x='mois', y='chiffre_affaires', color='categorie', markers=True,
              title="Évolution mensuelle du CA par catégorie")
fig.show()
""")

md("""**Question stratégique — Quelle catégorie doit être priorisée ou optimisée ?**

`Électronique` génère le CA le plus élevé grâce à un prix moyen élevé, mais avec la marge en % la plus faible (15 %) et un poids important en valeur absolue de la marge malgré ce taux réduit. `Mode` et `Beauté` affichent de meilleurs taux de marge. La catégorie à surveiller est celle qui combine **CA élevé et taux de retour élevé** (voir tableau `cat_stats` ci-dessus) : c'est elle qui pénalise le plus la rentabilité nette et mérite un plan d'action qualité produit / description / taille en priorité.""")

md("### 4.3 Analyse géographique")
code("""ville_stats = df_clean.groupby('ville').agg(
    ca=('chiffre_affaires', 'sum'),
    profit=('profit_net', 'sum'),
    taux_annulation=('statut_commande', lambda s: (s == 'Annulée').mean()),
    nb_commandes=('id_commande', 'count')
).sort_values('ca', ascending=False)
ville_stats
""")

code("""fig, ax = plt.subplots(figsize=(11, 5))
sns.barplot(x=ville_stats.index, y=ville_stats['ca'], hue=ville_stats.index, legend=False, ax=ax)
ax.set_title("Chiffre d'affaires par ville")
ax.set_ylabel("CA ($)")
plt.xticks(rotation=30)
plt.tight_layout()
plt.savefig('fig_villes.png', dpi=120)
plt.show()
""")

code("""croissance = df_clean.groupby(['mois', 'ville'])['chiffre_affaires'].sum().reset_index()
croissance['croissance_pct'] = croissance.groupby('ville')['chiffre_affaires'].pct_change() * 100
pivot_croissance = croissance.pivot(index='mois', columns='ville', values='croissance_pct')

plt.figure(figsize=(11, 5))
sns.heatmap(pivot_croissance.T, annot=True, fmt=".0f", cmap="RdYlGn", center=0, cbar_kws={'label': 'Croissance CA (%)'})
plt.title("Croissance mensuelle du CA par ville (%)")
plt.tight_layout()
plt.savefig('fig_croissance_villes.png', dpi=120)
plt.show()
""")

md("""**Question stratégique — Où devons-nous investir davantage ?**

Les villes combinant un CA élevé, un profit élevé et un faible taux d'annulation (voir `ville_stats`) sont les marchés à consolider en priorité avec plus de stock et de budget marketing. Les villes à CA plus faible mais en forte croissance mensuelle (heatmap verte en fin de période) représentent des marchés émergents à tester avec un budget mesuré, tandis qu'un taux d'annulation élevé signale un problème logistique local (délais, paiement à la livraison) à corriger avant d'investir davantage.""")

md("### 4.4 Analyse marketing")
code("""canal_stats = df_clean.groupby('canal_marketing').agg(
    ca=('chiffre_affaires', 'sum'),
    cout_marketing=('cout_marketing', 'sum'),
).reset_index()
canal_stats['roi'] = (canal_stats['ca'] - canal_stats['cout_marketing']) / canal_stats['cout_marketing']

clients_par_canal = df_clean.groupby('canal_marketing')['id_client'].nunique()
clients_recurrents_par_canal = df_clean[df_clean['nombre_commandes_par_client'] > 1].groupby('canal_marketing')['id_client'].nunique()
canal_stats['taux_retention'] = canal_stats['canal_marketing'].map(clients_recurrents_par_canal) / canal_stats['canal_marketing'].map(clients_par_canal)

canal_stats = canal_stats.sort_values('roi', ascending=False)
canal_stats
""")

code("""fig, axes = plt.subplots(1, 3, figsize=(16, 4.5))
sns.barplot(data=canal_stats, x='canal_marketing', y='ca', hue='canal_marketing', legend=False, ax=axes[0])
axes[0].set_title("CA par canal marketing")
axes[0].tick_params(axis='x', rotation=20)

sns.barplot(data=canal_stats, x='canal_marketing', y='roi', hue='canal_marketing', legend=False, ax=axes[1])
axes[1].set_title("ROI par canal (Revenus - Coût) / Coût")
axes[1].axhline(0, color='black', linewidth=0.8)
axes[1].tick_params(axis='x', rotation=20)

sns.barplot(data=canal_stats, x='canal_marketing', y='taux_retention', hue='canal_marketing', legend=False, ax=axes[2])
axes[2].set_title("Taux de rétention par canal")
axes[2].tick_params(axis='x', rotation=20)
plt.tight_layout()
plt.savefig('fig_marketing.png', dpi=120)
plt.show()
""")

md("""**Question stratégique — Quel canal mérite plus de budget ? Lequel doit être optimisé ou réduit ?**

Le canal avec le **ROI le plus élevé** (tableau `canal_stats`, trié par ROI décroissant) mérite un budget additionnel prioritaire : chaque dollar dépensé y génère le meilleur retour. À l'inverse, le canal en bas du classement — surtout s'il combine ROI faible **et** taux de rétention faible — doit être réduit ou entièrement revu (ciblage, créa, offre) avant d'y remettre du budget.""")

md("### 4.5 Analyse clients")
code("""nb_clients_total = df_clean['id_client'].nunique()
pct_recurrents = (df_clean.groupby('id_client')['id_commande'].nunique() > 1).mean()

print(f"Nombre total de clients : {nb_clients_total}")
print(f"% de clients récurrents (>1 commande) : {pct_recurrents:.1%}")
""")

code("""# Analyse Pareto (80/20)
ca_client = df_clean.groupby('id_client')['chiffre_affaires'].sum().sort_values(ascending=False)
cum_pct_ca = ca_client.cumsum() / ca_client.sum()
cum_pct_clients = np.arange(1, len(ca_client) + 1) / len(ca_client)

pct_clients_pour_80pct_ca = (cum_pct_ca <= 0.80).mean()
print(f"{pct_clients_pour_80pct_ca:.1%} des clients génèrent 80 % du chiffre d'affaires.")

plt.figure(figsize=(8, 5))
plt.plot(cum_pct_clients * 100, cum_pct_ca * 100, color='#1565c0')
plt.axhline(80, color='red', linestyle='--', linewidth=1)
plt.axvline(pct_clients_pour_80pct_ca * 100, color='red', linestyle='--', linewidth=1)
plt.xlabel("% des clients (triés par CA décroissant)")
plt.ylabel("% du CA cumulé")
plt.title("Courbe de Pareto — Concentration du CA par client")
plt.tight_layout()
plt.savefig('fig_pareto.png', dpi=120)
plt.show()
""")

code("""top10_clients = ca_client.head(10).reset_index()
top10_clients.columns = ['id_client', 'chiffre_affaires_total']
top10_clients
""")

code("""# Segmentation simple par valeur vie client (quantiles)
clv_client = df_clean.groupby('id_client')['valeur_vie_client'].first()
segments = pd.qcut(clv_client, q=3, labels=['Bronze', 'Argent', 'Or'])
segment_counts = segments.value_counts().reindex(['Bronze', 'Argent', 'Or'])

plt.figure(figsize=(6, 4.5))
segment_counts.plot(kind='bar', color=['#8d6e63', '#90a4ae', '#fbc02d'])
plt.title("Segmentation clients par valeur vie client (CLV)")
plt.ylabel("Nombre de clients")
plt.tight_layout()
plt.savefig('fig_segmentation.png', dpi=120)
plt.show()
""")

md("""**Question stratégique — Comment améliorer la rétention ?**

Avec un pourcentage de clients récurrents mesuré ci-dessus et une concentration Pareto marquée (une minorité de clients « Or » porte une part disproportionnée du CA), la priorité est un programme de fidélisation ciblé sur les clients « Argent » à fort potentiel pour les faire progresser vers « Or », combiné à une relance automatisée après un premier achat pour réduire le taux de clients à commande unique.""")

# ================================================================ 5. RECOMMANDATIONS
md("""## 5. Recommandations stratégiques

1. **Corriger la qualité de la donnée à la source** — le champ `categorie` et le prix (`-50`) montrent des bugs de saisie/capture récurrents ; un contrôle de validation à l'enregistrement de la commande éviterait de perdre du temps analyste et fiabiliserait le reporting.
2. **Concentrer le budget marketing sur le canal au meilleur ROI** (section 4.4) et revoir en profondeur — ou couper — le canal le moins performant.
3. **Traiter en priorité la catégorie à fort CA et fort taux de retour** (section 4.2) via un audit qualité produit / fiche produit, pour protéger la marge sans sacrifier le volume de vente.
4. **Prioriser l'investissement (stock, logistique, marketing local) sur les villes à CA et profit élevés avec faible taux d'annulation**, et enquêter sur la cause opérationnelle (paiement, délais) dans les villes à fort taux d'annulation avant d'y investir davantage.
5. **Lancer un programme de fidélisation ciblé sur le segment « Argent »**, pour augmenter le % de clients récurrents et réduire la dépendance au petit nombre de clients « Or » qui concentrent une large part du CA (risque de concentration mis en évidence par la courbe de Pareto).
""")

# ================================================================ CONCLUSION
md("""## Conclusion business orientée action

L'activité d'AfriMarket est globalement saine mais présente trois zones de friction actionnables immédiatement : (1) une partie du chiffre d'affaires est fragilisée par des taux de retour et d'annulation concentrés sur des segments identifiables (catégorie, ville), (2) le budget marketing n'est pas alloué de façon optimale entre canaux au regard de leur ROI réel, et (3) la valeur générée par la base clients repose sur une minorité de gros clients, un risque de concentration à réduire par la fidélisation.

**Prochaines étapes recommandées à 30/60/90 jours :** (30j) corriger les bugs de saisie à la source et rediriger le budget marketing vers le canal le plus rentable ; (60j) lancer l'audit qualité sur la catégorie la plus problématique et le programme de fidélisation ciblé ; (90j) réévaluer les KPIs de ce notebook pour mesurer l'impact des actions engagées.
""")

nb['cells'] = cells
nbf.write(nb, 'analyse_afrimarket.ipynb')
print("Notebook écrit :", len(cells), "cellules")
