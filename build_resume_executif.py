"""Génère le résumé exécutif AfriMarket au format Word (.docx), 5 pages maximum."""
from docx import Document
from docx.shared import Pt, Inches, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH

doc = Document()

# ---- Base style
style = doc.styles["Normal"]
style.font.name = "Calibri"
style.font.size = Pt(10.5)

DARK_BLUE = RGBColor(0x1B, 0x3A, 0x5C)
ACCENT = RGBColor(0xC0, 0x39, 0x2B)


def h1(text):
    p = doc.add_heading(text, level=1)
    for run in p.runs:
        run.font.color.rgb = DARK_BLUE


def h2(text):
    p = doc.add_heading(text, level=2)
    for run in p.runs:
        run.font.color.rgb = DARK_BLUE


def para(text, bold=False, italic=False, size=10.5):
    p = doc.add_paragraph()
    run = p.add_run(text)
    run.bold = bold
    run.italic = italic
    run.font.size = Pt(size)
    return p


def bullet(text):
    p = doc.add_paragraph(style="List Bullet")
    p.add_run(text)


# ---------------------------------------------------------------- Page de titre
title = doc.add_heading("AfriMarket — Résumé Exécutif", level=0)
for run in title.runs:
    run.font.color.rgb = DARK_BLUE
para("Analyse stratégique des données commerciales — 6 mois d'activité (juillet à décembre 2025)", italic=True)
para("Préparé par : Data Analyst — AfriMarket", size=9.5)
doc.add_paragraph()

# ---------------------------------------------------------------- 1. Contexte
h1("1. Contexte et objectif")
para(
    "AfriMarket est une entreprise e-commerce panafricaine opérant dans 8 villes d'Afrique francophone "
    "(Kinshasa, Abidjan, Dakar, Douala, Lomé, Cotonou, Libreville, Brazzaville) sur 4 catégories de produits "
    "(Électronique, Mode, Beauté, Maison). La direction constate des variations de chiffre d'affaires, un taux "
    "de retour préoccupant sur certains produits, des dépenses marketing élevées et des écarts de performance "
    "selon les villes. Cette analyse, réalisée sur 10 100 commandes brutes couvrant 6 mois, vise à objectiver "
    "ces constats et à formuler des recommandations actionnables."
)

# ---------------------------------------------------------------- 2. Qualité des données
h1("2. Qualité des données et nettoyage")
para(
    "Le fichier source contenait plusieurs anomalies significatives, corrigées avant analyse pour fiabiliser "
    "les résultats :"
)
bullet("100 commandes en doublon strict, supprimées.")
bullet("Une ville mal orthographiée (« Kinshassa » → « Kinshasa », 605 lignes corrigées).")
bullet(
    "Le champ « catégorie » corrompu sur 606 lignes (valeur « electronique » couvrant en réalité les 4 "
    "catégories) — reconstruit à 100 % de façon fiable à partir du nom de produit."
)
bullet(
    "632 prix négatifs, dont 610 valeurs sentinelles exactement égales à -50 (traitées comme manquantes et "
    "imputées par la médiane de leur catégorie), les 22 autres corrigées par valeur absolue (erreur de signe)."
)
bullet("614 remises négatives, corrigées par valeur absolue.")
bullet("608 commandes à quantité nulle (aucune vente réelle possible), supprimées.")
bullet("Incohérence de casse sur le statut des commandes (« retournée » vs « Livrée »/« Annulée »), uniformisée.")
para(
    "Après nettoyage, le jeu de données final (df_clean) compte environ 9 390 commandes exploitables. "
    "Faute de coût d'achat (COGS) fourni, la marge brute est estimée avec des taux assumés par catégorie "
    "(Électronique 15 %, Mode 45 %, Beauté 50 %, Maison 30 %), cohérents avec les standards du secteur.",
    italic=True, size=9.5,
)

# ---------------------------------------------------------------- 3. Performance globale
h1("3. Performance globale")
t = doc.add_table(rows=1, cols=2)
t.style = "Light Grid Accent 1"
hdr = t.rows[0].cells
hdr[0].text = "Indicateur"
hdr[1].text = "Valeur"
rows_data = [
    ("Chiffre d'affaires total", "2 496 812 $"),
    ("Profit net estimé", "396 354 $"),
    ("Panier moyen", "270,89 $"),
    ("Taux d'annulation", "1,9 %"),
    ("Taux de retour", "8,1 %"),
]
for k, v in rows_data:
    row = t.add_row().cells
    row[0].text = k
    row[1].text = v
doc.add_paragraph()

# ---------------------------------------------------------------- 4. Catégories
h1("4. Analyse par catégorie")
para(
    "La catégorie Électronique domine très largement le chiffre d'affaires (1,82 M$, soit 73 % du CA total) "
    "mais affiche aussi le taux de retour le plus élevé (15,3 %), près du double de la moyenne globale (8,1 %) "
    "et 2 à 5 fois supérieur aux autres catégories (Mode 7,3 %, Maison 4,9 %, Beauté 2,8 %)."
)
para("Priorité stratégique : ", bold=True)
para(
    "auditer la qualité produit de l'Électronique (fiches produit, fiabilité fournisseur) en priorité absolue, "
    "car chaque point de taux de retour gagné y a un impact démesuré sur la rentabilité nette compte tenu de "
    "son poids dans le CA. Beauté et Maison, à faible taux de retour, peuvent être développées commercialement "
    "sans risque additionnel."
)

# ---------------------------------------------------------------- 5. Géographie
h1("5. Analyse géographique")
para(
    "Kinshasa est le premier marché (753 k$ de CA, 119 k$ de profit) avec un taux d'annulation quasi nul "
    "(0,3 %), suivi d'Abidjan et Dakar aux profils tout aussi sains (annulation à 0 %)."
)
p = para("")
run = p.add_run("Alerte opérationnelle — Douala : ")
run.bold = True
run.font.color.rgb = ACCENT
p.add_run(
    "taux d'annulation de 12,9 %, contre environ 0 % partout ailleurs. Cet écart anormal signale un problème "
    "local spécifique (logistique, paiement à la livraison, fiabilité du dernier kilomètre) à corriger avant "
    "d'y augmenter le budget marketing."
)

# ---------------------------------------------------------------- 6. Marketing
h1("6. Analyse marketing")
t2 = doc.add_table(rows=1, cols=4)
t2.style = "Light Grid Accent 1"
hdr = t2.rows[0].cells
for i, h in enumerate(["Canal", "CA", "Coût marketing", "ROI"]):
    hdr[i].text = h
canal_rows = [
    ("Email", "527 916 $", "2 349 $", "≈ 224x"),
    ("Google Ads", "663 215 $", "13 159 $", "≈ 49x"),
    ("Instagram Ads", "946 039 $", "37 637 $", "≈ 24x"),
    ("Influenceur", "359 641 $", "16 360 $", "≈ 21x"),
]
for row_vals in canal_rows:
    row = t2.add_row().cells
    for i, val in enumerate(row_vals):
        row[i].text = val
doc.add_paragraph()
para(
    "Email affiche un ROI hors norme (≈224x) grâce à un coût très faible : ce canal mérite un test de "
    "montée en budget pour vérifier si ce ROI se maintient à plus grande échelle. Google Ads est le meilleur "
    "canal parmi ceux à gros volume et doit recevoir la priorité budgétaire « at scale ». Instagram Ads, qui "
    "consomme le plus gros budget pour le ROI le plus faible des canaux à volume, doit être optimisé "
    "(ciblage, créas) avant tout réinvestissement."
)

# ---------------------------------------------------------------- 7. Clients
h1("7. Analyse clients")
para(
    "1 747 clients actifs sur la période, dont 74 % sont récurrents (plus d'une commande) — un socle de "
    "fidélité solide. L'analyse Pareto révèle cependant que 31,5 % des clients génèrent 80 % du chiffre "
    "d'affaires : une concentration significative qui expose l'entreprise si ces clients à forte valeur se "
    "détournent."
)
para(
    "Priorité : programme de fidélisation ciblé sur le segment « Argent » pour le faire progresser vers "
    "« Or », combiné à une relance automatisée des clients à commande unique (26 %) pour élargir la base "
    "récurrente."
)

# ---------------------------------------------------------------- 8. Recommandations
h1("8. Cinq recommandations stratégiques")
recos = [
    "Corriger la qualité de la donnée à la source (catégorie, prix sentinelle -50) via des contrôles de "
    "validation à la saisie de commande.",
    "Réallouer le budget marketing vers Email et Google Ads (ROI le plus élevé) et revoir en profondeur le "
    "ciblage d'Instagram Ads (plus gros budget, ROI le plus faible des canaux à volume).",
    "Auditer en priorité la qualité produit de l'Électronique (73 % du CA, taux de retour double de la "
    "moyenne).",
    "Enquêter immédiatement sur l'anomalie logistique de Douala (12,9 % d'annulation) avant d'y investir "
    "davantage, et consolider l'investissement sur Kinshasa, Abidjan et Dakar.",
    "Lancer un programme de fidélisation ciblé sur le segment « Argent » et une relance des clients à "
    "commande unique, pour réduire la dépendance aux 31,5 % de clients qui portent 80 % du CA.",
]
for i, r in enumerate(recos, 1):
    p = doc.add_paragraph(style="List Number")
    p.add_run(r)

# ---------------------------------------------------------------- 9. Conclusion
h1("9. Conclusion business orientée action")
para(
    "AfriMarket a un modèle rentable (396 k$ de profit net estimé sur 6 mois) mais concentré sur des risques "
    "identifiables et actionnables : dépendance à une catégorie à fort taux de retour, anomalie opérationnelle "
    "localisée, allocation marketing sous-optimale et concentration de la valeur sur une minorité de clients."
)
para("Feuille de route à 30/60/90 jours :", bold=True)
bullet(
    "30 jours : corriger les bugs de saisie (catégorie, prix), réallouer une première tranche de budget "
    "d'Instagram Ads vers Email/Google Ads, ouvrir une enquête opérationnelle sur Douala."
)
bullet(
    "60 jours : lancer l'audit qualité produit sur l'Électronique et le programme de fidélisation ciblé "
    "sur le segment Argent."
)
bullet(
    "90 jours : ré-exécuter l'analyse sur les données à jour pour mesurer l'impact des actions engagées "
    "(taux de retour Électronique, taux d'annulation Douala, ROI par canal)."
)

doc.save("Resume_Executif_AfriMarket.docx")
print("Résumé exécutif généré : Resume_Executif_AfriMarket.docx")
