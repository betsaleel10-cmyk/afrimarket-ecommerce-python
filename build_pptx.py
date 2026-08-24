"""Génère la présentation PowerPoint AfriMarket pour la direction (charte graphique de l'entreprise)."""
from pptx import Presentation
from pptx.util import Inches, Pt, Emu
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.shapes import MSO_SHAPE
from pptx.oxml.ns import qn
import copy

from brand import NAVY, CYAN, NAVY_DARK, GRAY_BG, TEXT_DARK, ALERT, WHITE

def rgb(t):
    return RGBColor(*t)

NAVY_C, CYAN_C, NAVYD_C, GRAYBG_C, TEXT_C, ALERT_C, WHITE_C = map(rgb, [NAVY, CYAN, NAVY_DARK, GRAY_BG, TEXT_DARK, ALERT, WHITE])

SW, SH = Inches(13.333), Inches(7.5)
LOGO = "assets/logo_afrimarket.png"

prs = Presentation()
prs.slide_width = SW
prs.slide_height = SH
BLANK = prs.slide_layouts[6]


def add_slide():
    return prs.slides.add_slide(BLANK)


def set_background(slide, color):
    bg = slide.background
    bg.fill.solid()
    bg.fill.fore_color.rgb = color


def add_rect(slide, x, y, w, h, color, line=False):
    shp = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, x, y, w, h)
    shp.fill.solid()
    shp.fill.fore_color.rgb = color
    if line:
        shp.line.color.rgb = color
    else:
        shp.line.fill.background()
    shp.shadow.inherit = False
    return shp


def add_text(slide, x, y, w, h, text, size=18, color=TEXT_C, bold=False, align=PP_ALIGN.LEFT,
             font="Segoe UI", anchor=MSO_ANCHOR.TOP, italic=False, line_spacing=1.0):
    box = slide.shapes.add_textbox(x, y, w, h)
    tf = box.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = anchor
    lines = text.split("\n")
    for i, line in enumerate(lines):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment = align
        p.line_spacing = line_spacing
        r = p.add_run()
        r.text = line
        r.font.size = Pt(size)
        r.font.bold = bold
        r.font.italic = italic
        r.font.color.rgb = color
        r.font.name = font
    return box


def add_bullets(slide, x, y, w, h, items, size=15, color=TEXT_C, bold_first=False, space_after=10,
                 marker_color=CYAN_C):
    box = slide.shapes.add_textbox(x, y, w, h)
    tf = box.text_frame
    tf.word_wrap = True
    for i, item in enumerate(items):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.space_after = Pt(space_after)
        r = p.add_run()
        r.text = f"●  {item}"
        r.font.size = Pt(size)
        r.font.color.rgb = color
        r.font.name = "Segoe UI"
    return box


def add_footer(slide, page_num, total=12, label="AfriMarket — Analyse Stratégique"):
    add_rect(slide, 0, SH - Inches(0.32), SW, Inches(0.32), NAVY_C)
    add_text(slide, Inches(0.4), SH - Inches(0.34), Inches(6), Inches(0.32), label,
              size=9, color=WHITE_C, anchor=MSO_ANCHOR.MIDDLE)
    add_text(slide, SW - Inches(1.4), SH - Inches(0.34), Inches(1.0), Inches(0.32), f"{page_num:02d}",
              size=9, color=CYAN_C, bold=True, align=PP_ALIGN.RIGHT, anchor=MSO_ANCHOR.MIDDLE)


def add_section_header(slide, kicker, title):
    add_rect(slide, 0, 0, SW, Inches(1.15), NAVY_C)
    add_rect(slide, 0, Inches(1.15), SW, Pt(3), CYAN_C)
    add_text(slide, Inches(0.5), Inches(0.12), Inches(8), Inches(0.3), kicker.upper(),
              size=12, color=CYAN_C, bold=True)
    add_text(slide, Inches(0.5), Inches(0.4), Inches(11), Inches(0.7), title,
              size=26, color=WHITE_C, bold=True)
    slide.shapes.add_picture(LOGO, SW - Inches(1.0), Inches(0.18), height=Inches(0.78))


def add_stat_card(slide, x, y, w, h, value, label, value_color=NAVY_C, alert=False):
    card = add_rect(slide, x, y, w, h, WHITE_C)
    card.line.color.rgb = ALERT_C if alert else RGBColor(0xE0, 0xE3, 0xEC)
    card.line.width = Pt(1.5 if alert else 1)
    add_rect(slide, x, y, w, Pt(4), ALERT_C if alert else CYAN_C)
    add_text(slide, x + Inches(0.1), y + Inches(0.18), w - Inches(0.2), Inches(0.6), value,
              size=26, color=ALERT_C if alert else NAVY_C, bold=True, align=PP_ALIGN.CENTER)
    add_text(slide, x + Inches(0.1), y + h - Inches(0.55), w - Inches(0.2), Inches(0.5), label,
              size=11, color=TEXT_C, align=PP_ALIGN.CENTER)


# ==================================================================== SLIDE 1 — TITRE
s = add_slide()
set_background(s, NAVY_C)
add_rect(s, 0, SH - Inches(0.18), SW, Inches(0.18), CYAN_C)
s.shapes.add_picture(LOGO, Inches(5.67), Inches(0.9), height=Inches(2.0))
add_text(s, Inches(1), Inches(3.2), Inches(11.33), Inches(1.1), "AfriMarket",
         size=44, color=WHITE_C, bold=True, align=PP_ALIGN.CENTER)
add_text(s, Inches(1), Inches(4.05), Inches(11.33), Inches(0.7), "Analyse Stratégique des Données Commerciales",
         size=20, color=CYAN_C, align=PP_ALIGN.CENTER)
add_text(s, Inches(1), Inches(4.7), Inches(11.33), Inches(0.5), "Présentation à la Direction  ·  6 mois d'activité (Juillet – Décembre 2025)",
         size=13, color=RGBColor(0xC7, 0xD1, 0xE8), align=PP_ALIGN.CENTER, italic=True)

# ==================================================================== SLIDE 2 — SOMMAIRE
s = add_slide()
set_background(s, WHITE_C)
add_section_header(s, "Sommaire", "Ce que couvre cette présentation")
items = [
    "Contexte et objectif de l'analyse",
    "Qualité des données et méthodologie",
    "Performance globale (CA, profit, panier moyen)",
    "Analyse par catégorie de produits",
    "Analyse géographique (villes)",
    "Analyse marketing (ROI par canal)",
    "Analyse clients (fidélité, concentration)",
    "5 recommandations stratégiques",
    "Feuille de route à 30 / 60 / 90 jours",
]
add_bullets(s, Inches(0.8), Inches(1.6), Inches(11.5), Inches(5), items, size=17, space_after=14)
add_footer(s, 2)

# ==================================================================== SLIDE 3 — CONTEXTE
s = add_slide()
set_background(s, WHITE_C)
add_section_header(s, "Contexte", "Pourquoi cette analyse")
add_text(s, Inches(0.8), Inches(1.5), Inches(7.3), Inches(4.8),
         "AfriMarket est une entreprise e-commerce panafricaine, présente dans 8 villes "
         "d'Afrique francophone, sur 4 catégories : Électronique, Mode, Beauté, Maison.\n\n"
         "La direction a identifié plusieurs signaux à clarifier :", size=15, line_spacing=1.2)
add_bullets(s, Inches(0.8), Inches(3.3), Inches(7.3), Inches(3), [
    "Des variations importantes du chiffre d'affaires",
    "Un taux de retour préoccupant sur certains produits",
    "Des dépenses marketing élevées, à l'efficacité incertaine",
    "Des écarts de performance selon les villes",
], size=15, space_after=12)
add_rect(s, Inches(8.5), Inches(1.5), Inches(4.0), Inches(4.6), GRAYBG_C)
add_text(s, Inches(8.8), Inches(1.75), Inches(3.4), Inches(0.5), "Périmètre de l'étude", size=14, bold=True, color=NAVY_C)
add_bullets(s, Inches(8.8), Inches(2.3), Inches(3.4), Inches(3.6), [
    "10 100 commandes brutes analysées",
    "6 mois d'historique (Juil. – Déc. 2025)",
    "9 390 commandes exploitables après nettoyage",
    "1 747 clients actifs",
], size=13, space_after=14)
add_footer(s, 3)

# ==================================================================== SLIDE 4 — METHODOLOGIE
s = add_slide()
set_background(s, WHITE_C)
add_section_header(s, "Méthodologie", "Fiabiliser la donnée avant d'analyser")
add_text(s, Inches(0.8), Inches(1.5), Inches(11.5), Inches(0.6),
         "Le fichier brut contenait des anomalies significatives, corrigées avant analyse :", size=15)
problems = [
    ("100", "doublons stricts\nsupprimés"),
    ("606", "lignes de catégorie\ncorrompue, reconstruites"),
    ("610", "prix sentinelles (-50)\nimputés par médiane"),
    ("614", "remises négatives\ncorrigées (valeur absolue)"),
    ("608", "quantités nulles\nsupprimées"),
]
x0 = Inches(0.6)
card_w = Inches(2.32)
gap = Inches(0.12)
for i, (num, label) in enumerate(problems):
    x = x0 + i * (card_w + gap)
    add_stat_card(s, x, Inches(2.3), card_w, Inches(2.0), num, label)
add_text(s, Inches(0.8), Inches(4.7), Inches(11.5), Inches(1.7),
         "Résultat : un jeu de données propre et enrichi (df_clean) de nouvelles variables business "
         "(chiffre d'affaires, marge brute, profit net estimé, valeur vie client...), utilisé pour "
         "l'ensemble des analyses qui suivent et pour le dashboard interactif.", size=14, italic=True,
         color=NAVY_C, line_spacing=1.2)
add_footer(s, 4)

# ==================================================================== SLIDE 5 — KPIs GLOBAUX
s = add_slide()
set_background(s, WHITE_C)
add_section_header(s, "Performance globale", "Les chiffres clés des 6 derniers mois")
kpis = [
    ("2,50 M$", "Chiffre d'affaires total"),
    ("396 k$", "Profit net estimé"),
    ("270,89 $", "Panier moyen"),
    ("1,9 %", "Taux d'annulation"),
    ("8,1 %", "Taux de retour"),
]
card_w = Inches(2.32)
for i, (num, label) in enumerate(kpis):
    x = x0 + i * (card_w + gap)
    add_stat_card(s, x, Inches(2.6), card_w, Inches(2.1), num, label)
add_rect(s, Inches(0.8), Inches(5.2), Inches(11.5), Inches(1.4), GRAYBG_C)
add_text(s, Inches(1.1), Inches(5.4), Inches(11), Inches(1.1),
         "Un modèle rentable sur la période, avec une friction opérationnelle limitée en moyenne "
         "(annulation 1,9 %) mais un taux de retour à surveiller, très concentré sur une catégorie "
         "(voir slide suivante).", size=13, color=NAVY_C, italic=True, line_spacing=1.2)
add_footer(s, 5)

# ==================================================================== SLIDE 6 — CATEGORIES
s = add_slide()
set_background(s, WHITE_C)
add_section_header(s, "Analyse par catégorie", "Électronique : moteur de CA... et de retours")
s.shapes.add_picture("charts_brand/categorie_ca.png", Inches(0.5), Inches(1.45), height=Inches(2.85))
s.shapes.add_picture("charts_brand/categorie_retour.png", Inches(6.8), Inches(1.45), height=Inches(2.85))
add_rect(s, Inches(0.5), Inches(4.55), Inches(12.33), Inches(2.35), GRAYBG_C)
add_text(s, Inches(0.8), Inches(4.75), Inches(11.7), Inches(0.4), "Constat & recommandation", size=14, bold=True, color=NAVY_C)
add_text(s, Inches(0.8), Inches(5.2), Inches(11.7), Inches(1.6),
         "L'Électronique représente 73 % du CA total (1,82 M$) mais un taux de retour de 15,3 %, "
         "près du double de la moyenne (8,1 %) et jusqu'à 5x supérieur aux autres catégories. "
         "Chaque point de retour gagné ici a un impact démesuré sur la rentabilité nette.\n"
         "→ Priorité n°1 : audit qualité produit sur l'Électronique. Beauté et Maison, à faible "
         "taux de retour, peuvent être développées sans risque additionnel.", size=13.5, line_spacing=1.25)
add_footer(s, 6)

# ==================================================================== SLIDE 7 — VILLES
s = add_slide()
set_background(s, WHITE_C)
add_section_header(s, "Analyse géographique", "Douala : une anomalie opérationnelle isolée")
s.shapes.add_picture("charts_brand/villes_ca.png", Inches(0.4), Inches(1.4), height=Inches(2.9))
s.shapes.add_picture("charts_brand/villes_annulation.png", Inches(6.9), Inches(1.4), height=Inches(2.9))
add_rect(s, Inches(0.5), Inches(4.55), Inches(12.33), Inches(2.35), RGBColor(0xFB, 0xEA, 0xEA))
add_text(s, Inches(0.8), Inches(4.75), Inches(11.7), Inches(0.4), "⚠ Alerte opérationnelle", size=14, bold=True, color=ALERT_C)
add_text(s, Inches(0.8), Inches(5.2), Inches(11.7), Inches(1.6),
         "Kinshasa (753 k$ de CA), Abidjan et Dakar affichent un taux d'annulation quasi nul (<1%) : "
         "des marchés sains à consolider en priorité (stock, budget marketing).\n"
         "Douala affiche 12,9 % d'annulation, contre ~0 % partout ailleurs — un écart anormal qui "
         "pointe vers un problème local (logistique, paiement à la livraison). À corriger avant "
         "d'y investir davantage.", size=13.5, color=TEXT_C, line_spacing=1.25)
add_footer(s, 7)

# ==================================================================== SLIDE 8 — MARKETING
s = add_slide()
set_background(s, WHITE_C)
add_section_header(s, "Analyse marketing", "Réallouer le budget vers les canaux les plus rentables")
s.shapes.add_picture("charts_brand/marketing_roi.png", Inches(0.6), Inches(1.5), height=Inches(3.6))
add_rect(s, Inches(7.3), Inches(1.5), Inches(5.5), Inches(3.6), GRAYBG_C)
add_text(s, Inches(7.6), Inches(1.7), Inches(5), Inches(0.4), "ROI = (Revenus - Coût) / Coût", size=13, bold=True, color=NAVY_C)
add_bullets(s, Inches(7.6), Inches(2.25), Inches(5), Inches(2.8), [
    "Email : ROI ≈224x pour seulement 2 349 $ de coût — à tester à plus grande échelle",
    "Google Ads : ROI ≈49x, le meilleur canal parmi ceux à gros volume — priorité budgétaire",
    "Instagram Ads : plus gros budget (37 600 $) mais ROI le plus faible (≈24x) — à optimiser (ciblage, créas) avant tout réinvestissement",
], size=13, space_after=14)
add_footer(s, 8)

# ==================================================================== SLIDE 9 — CLIENTS
s = add_slide()
set_background(s, WHITE_C)
add_section_header(s, "Analyse clients", "Une base fidèle, mais concentrée")
s.shapes.add_picture("charts_brand/pareto.png", Inches(0.5), Inches(1.4), height=Inches(3.2))
s.shapes.add_picture("charts_brand/segmentation.png", Inches(7.2), Inches(1.4), height=Inches(3.2))
add_rect(s, Inches(0.5), Inches(4.8), Inches(12.33), Inches(2.1), GRAYBG_C)
add_text(s, Inches(0.8), Inches(5.0), Inches(11.7), Inches(1.7),
         "1 747 clients actifs, 74 % récurrents (plus d'1 commande) — un socle de fidélité solide.\n"
         "Mais 31,5 % des clients génèrent 80 % du CA : une concentration qui expose l'entreprise si "
         "ces gros clients se détournent.\n"
         "→ Programme de fidélisation ciblé sur le segment « Argent » + relance des clients à commande unique (26 %).",
         size=13.5, line_spacing=1.25)
add_footer(s, 9)

# ==================================================================== SLIDE 10 — RECOMMANDATIONS
s = add_slide()
set_background(s, NAVY_C)
add_text(s, Inches(0.6), Inches(0.35), Inches(10), Inches(0.7), "5 Recommandations Stratégiques",
         size=28, color=WHITE_C, bold=True)
add_rect(s, Inches(0.6), Inches(1.05), Inches(3), Pt(3), CYAN_C)
s.shapes.add_picture(LOGO, SW - Inches(1.0), Inches(0.18), height=Inches(0.78))

recos = [
    "Corriger la qualité de la donnée à la source (catégorie, prix sentinelle)",
    "Réallouer le budget marketing vers Email et Google Ads ; optimiser Instagram Ads",
    "Auditer la qualité produit de l'Électronique (73 % du CA, retours élevés)",
    "Enquêter sur l'anomalie logistique de Douala avant d'y investir davantage",
    "Lancer un programme de fidélisation ciblé sur le segment « Argent »",
]
y = Inches(1.5)
for i, r in enumerate(recos, 1):
    add_rect(s, Inches(0.6), y, Inches(0.7), Inches(0.9), CYAN_C)
    add_text(s, Inches(0.6), y, Inches(0.7), Inches(0.9), str(i), size=26, bold=True, color=NAVY_C,
              align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)
    add_text(s, Inches(1.5), y, Inches(11.2), Inches(0.9), r, size=16, color=WHITE_C, anchor=MSO_ANCHOR.MIDDLE)
    y += Inches(1.05)
add_footer(s, 10)

# ==================================================================== SLIDE 11 — ROADMAP
s = add_slide()
set_background(s, WHITE_C)
add_section_header(s, "Feuille de route", "Plan d'action 30 / 60 / 90 jours")
phases = [
    ("30 JOURS", "Corriger les bugs de saisie (catégorie, prix) ; réallouer une première tranche de "
                 "budget d'Instagram Ads vers Email/Google Ads ; ouvrir une enquête opérationnelle sur Douala."),
    ("60 JOURS", "Lancer l'audit qualité produit sur l'Électronique et le programme de fidélisation "
                 "ciblé sur le segment Argent."),
    ("90 JOURS", "Ré-exécuter l'analyse sur les données à jour pour mesurer l'impact des actions "
                 "engagées (retours Électronique, annulations Douala, ROI par canal)."),
]
card_w = Inches(3.9)
gap2 = Inches(0.25)
for i, (phase, desc) in enumerate(phases):
    x = Inches(0.6) + i * (card_w + gap2)
    add_rect(s, x, Inches(1.7), card_w, Inches(4.6), GRAYBG_C)
    add_rect(s, x, Inches(1.7), card_w, Inches(0.7), NAVY_C)
    add_text(s, x, Inches(1.7), card_w, Inches(0.7), phase, size=18, bold=True, color=WHITE_C,
              align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)
    add_text(s, x + Inches(0.3), Inches(2.6), card_w - Inches(0.6), Inches(3.5), desc,
              size=13.5, color=TEXT_C, line_spacing=1.3)
add_footer(s, 11)

# ==================================================================== SLIDE 12 — MERCI
s = add_slide()
set_background(s, NAVY_C)
s.shapes.add_picture(LOGO, Inches(5.92), Inches(1.7), height=Inches(1.5))
add_text(s, Inches(1), Inches(3.5), Inches(11.33), Inches(0.9), "Merci de votre attention",
         size=34, color=WHITE_C, bold=True, align=PP_ALIGN.CENTER)
add_text(s, Inches(1), Inches(4.35), Inches(11.33), Inches(0.6), "Questions & discussion",
         size=16, color=CYAN_C, align=PP_ALIGN.CENTER)
add_rect(s, 0, SH - Inches(0.18), SW, Inches(0.18), CYAN_C)

prs.save("Presentation_AfriMarket.pptx")
print("Présentation générée : Presentation_AfriMarket.pptx —", len(prs.slides), "slides")
