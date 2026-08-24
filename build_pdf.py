"""Génère le rapport PDF AfriMarket (charte graphique de l'entreprise) avec reportlab."""
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import cm, mm
from reportlab.lib import colors
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, Image, PageBreak,
    HRFlowable, KeepTogether, Flowable
)
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.enums import TA_LEFT, TA_CENTER, TA_JUSTIFY
from reportlab.pdfgen import canvas as pdfcanvas

from brand import NAVY_HEX, CYAN_HEX, ALERT_HEX, GRAY_BG_HEX, TEXT_DARK_HEX

NAVY = colors.HexColor(NAVY_HEX)
CYAN = colors.HexColor(CYAN_HEX)
ALERT = colors.HexColor(ALERT_HEX)
GRAY_BG = colors.HexColor(GRAY_BG_HEX)
TEXT_DARK = colors.HexColor(TEXT_DARK_HEX)
LOGO = "assets/logo_afrimarket.png"

PAGE_W, PAGE_H = A4

styles = getSampleStyleSheet()
styles.add(ParagraphStyle("H1Brand", fontName="Helvetica-Bold", fontSize=18, textColor=NAVY,
                           spaceBefore=4, spaceAfter=10, leading=22))
styles.add(ParagraphStyle("H2Brand", fontName="Helvetica-Bold", fontSize=13, textColor=NAVY,
                           spaceBefore=10, spaceAfter=6, leading=16))
styles.add(ParagraphStyle("BodyBrand", fontName="Helvetica", fontSize=10.3, textColor=TEXT_DARK,
                           leading=15, alignment=TA_JUSTIFY, spaceAfter=8))
styles.add(ParagraphStyle("BulletBrand", fontName="Helvetica", fontSize=10.3, textColor=TEXT_DARK,
                           leading=14.5, leftIndent=14, bulletIndent=2, spaceAfter=5))
styles.add(ParagraphStyle("CoverTitle", fontName="Helvetica-Bold", fontSize=30, textColor=colors.white,
                           alignment=TA_CENTER, leading=36))
styles.add(ParagraphStyle("CoverSubtitle", fontName="Helvetica", fontSize=14, textColor=CYAN,
                           alignment=TA_CENTER, leading=18))
styles.add(ParagraphStyle("CoverMeta", fontName="Helvetica-Oblique", fontSize=10, textColor=colors.HexColor("#C7D1E8"),
                           alignment=TA_CENTER, leading=14))
styles.add(ParagraphStyle("Kicker", fontName="Helvetica-Bold", fontSize=9, textColor=CYAN,
                           spaceAfter=2, leading=11))
styles.add(ParagraphStyle("AlertTitle", fontName="Helvetica-Bold", fontSize=11, textColor=ALERT,
                           spaceAfter=4))
styles.add(ParagraphStyle("StatNum", fontName="Helvetica-Bold", fontSize=17, textColor=NAVY, alignment=TA_CENTER))
styles.add(ParagraphStyle("StatLabel", fontName="Helvetica", fontSize=8.3, textColor=TEXT_DARK, alignment=TA_CENTER, leading=10))


def section(kicker, title):
    return [
        Paragraph(kicker.upper(), styles["Kicker"]),
        Paragraph(title, styles["H1Brand"]),
        HRFlowable(width="100%", thickness=2, color=CYAN, spaceAfter=12),
    ]


def bullets(items):
    return [Paragraph(f"●&nbsp;&nbsp;{t}", styles["BulletBrand"]) for t in items]


def stat_row(stats, col_w):
    cells = []
    for num, label in stats:
        cell = Table(
            [[Paragraph(num, styles["StatNum"])], [Paragraph(label, styles["StatLabel"])]],
            colWidths=[col_w], rowHeights=[26, 26],
        )
        cell.setStyle(TableStyle([
            ("BOX", (0, 0), (-1, -1), 0.8, colors.HexColor("#D5D9E3")),
            ("LINEABOVE", (0, 0), (0, 0), 2.5, CYAN),
            ("TOPPADDING", (0, 0), (-1, -1), 4),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 2),
            ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ]))
        cells.append(cell)
    t = Table([cells], colWidths=[col_w] * len(stats))
    t.setStyle(TableStyle([("LEFTPADDING", (0, 0), (-1, -1), 3), ("RIGHTPADDING", (0, 0), (-1, -1), 3)]))
    return t


def alert_box(title, text, width):
    content = [Paragraph(f"⚠ {title}", styles["AlertTitle"]), Paragraph(text, styles["BodyBrand"])]
    t = Table([[content]], colWidths=[width])
    t.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), colors.HexColor("#FBEAEA")),
        ("BOX", (0, 0), (-1, -1), 0, colors.white),
        ("LEFTPADDING", (0, 0), (-1, -1), 12),
        ("RIGHTPADDING", (0, 0), (-1, -1), 12),
        ("TOPPADDING", (0, 0), (-1, -1), 10),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 10),
    ]))
    return t


def info_box(text, width):
    t = Table([[Paragraph(text, styles["BodyBrand"])]], colWidths=[width])
    t.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), GRAY_BG),
        ("LEFTPADDING", (0, 0), (-1, -1), 12),
        ("RIGHTPADDING", (0, 0), (-1, -1), 12),
        ("TOPPADDING", (0, 0), (-1, -1), 10),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 10),
    ]))
    return t


def image_pair(path1, path2, total_width, aspect=0.62, gap=10):
    w = (total_width - gap) / 2
    h = w * aspect
    t = Table([[Image(path1, width=w, height=h), Image(path2, width=w, height=h)]],
              colWidths=[w, w])
    t.setStyle(TableStyle([
        ("LEFTPADDING", (0, 0), (-1, -1), 0),
        ("RIGHTPADDING", (0, 0), (0, 0), gap),
        ("RIGHTPADDING", (1, 0), (1, 0), 0),
        ("TOPPADDING", (0, 0), (-1, -1), 0),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 0),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
    ]))
    return t


def data_table(header, rows, col_widths):
    data = [header] + rows
    t = Table(data, colWidths=col_widths, repeatRows=1)
    t.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), NAVY),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
        ("FONTNAME", (0, 1), (-1, -1), "Helvetica"),
        ("FONTSIZE", (0, 0), (-1, -1), 9.3),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, GRAY_BG]),
        ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#D5D9E3")),
        ("ALIGN", (1, 0), (-1, -1), "CENTER"),
        ("TOPPADDING", (0, 0), (-1, -1), 6),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
    ]))
    return t


# ---------------------------------------------------------------- Cover page (dessinée en pleine page via canvas)
class CoverPage(Flowable):
    def __init__(self, width, height):
        Flowable.__init__(self)
        self.width = width
        self.height = height

    def draw(self):
        c = self.canv
        c.saveState()
        c.setFillColor(NAVY)
        c.rect(-2 * cm, -2 * cm, self.width + 4 * cm, self.height + 4 * cm, fill=1, stroke=0)
        c.setFillColor(CYAN)
        c.rect(-2 * cm, -2 * cm, self.width + 4 * cm, 0.35 * cm, fill=1, stroke=0)

        logo_size = 3.6 * cm
        c.drawImage(LOGO, (self.width - logo_size) / 2, self.height - 6.5 * cm,
                    width=logo_size, height=logo_size, mask="auto")

        c.setFillColor(colors.white)
        c.setFont("Helvetica-Bold", 30)
        c.drawCentredString(self.width / 2, self.height - 8.6 * cm, "AfriMarket")

        c.setFillColor(CYAN)
        c.setFont("Helvetica", 15)
        c.drawCentredString(self.width / 2, self.height - 9.5 * cm, "Rapport d'Analyse Stratégique")

        c.setFillColor(colors.HexColor("#C7D1E8"))
        c.setFont("Helvetica-Oblique", 10)
        c.drawCentredString(self.width / 2, self.height - 10.2 * cm,
                             "6 mois d'activité commerciale — Juillet à Décembre 2025")
        c.drawCentredString(self.width / 2, self.height - 10.7 * cm, "Préparé pour la Direction")
        c.restoreState()


def header_footer(canv, doc):
    canv.saveState()
    canv.setFillColor(NAVY)
    canv.rect(0, PAGE_H - 1.15 * cm, PAGE_W, 1.15 * cm, fill=1, stroke=0)
    canv.drawImage(LOGO, PAGE_W - 1.6 * cm, PAGE_H - 1.05 * cm, width=0.9 * cm, height=0.9 * cm, mask="auto")
    canv.setFillColor(colors.white)
    canv.setFont("Helvetica-Bold", 9)
    canv.drawString(1.5 * cm, PAGE_H - 0.75 * cm, "AFRIMARKET — RAPPORT D'ANALYSE STRATÉGIQUE")

    canv.setFillColor(NAVY)
    canv.rect(0, 0, PAGE_W, 0.9 * cm, fill=1, stroke=0)
    canv.setFillColor(colors.white)
    canv.setFont("Helvetica", 8.5)
    canv.drawString(1.5 * cm, 0.32 * cm, "Document confidentiel — usage interne")
    canv.setFillColor(CYAN)
    canv.setFont("Helvetica-Bold", 8.5)
    canv.drawRightString(PAGE_W - 1.5 * cm, 0.32 * cm, f"Page {doc.page - 1}")
    canv.restoreState()


def cover_only(canv, doc):
    pass  # la page de garde gère son propre fond, pas de header/footer standard


story = []
CW = PAGE_W - 2 * 2 * cm  # largeur utile (marges 2cm de chaque côté)

# ---------------------------------------------------------------- COVER
# Marge de sécurité de 20pt sous la taille théorique pour tenir compte du padding interne du frame reportlab.
story.append(CoverPage(PAGE_W - 4 * cm - 20, PAGE_H - 4 * cm - 20))
story.append(PageBreak())

# ---------------------------------------------------------------- 1. CONTEXTE
story += section("Contexte", "1. Contexte et objectif")
story.append(Paragraph(
    "AfriMarket est une entreprise e-commerce panafricaine opérant dans 8 villes d'Afrique francophone "
    "(Kinshasa, Abidjan, Dakar, Douala, Lomé, Cotonou, Libreville, Brazzaville) sur 4 catégories de produits "
    "(Électronique, Mode, Beauté, Maison). La direction a constaté des variations importantes du chiffre "
    "d'affaires, un taux de retour préoccupant sur certains produits, des dépenses marketing élevées et des "
    "différences de performance selon les villes.", styles["BodyBrand"]))
story.append(Paragraph(
    "Ce rapport présente une analyse stratégique complète, réalisée sur 10 100 commandes brutes couvrant "
    "6 mois d'activité (juillet à décembre 2025), afin d'objectiver ces constats et de formuler des "
    "recommandations actionnables pour la direction.", styles["BodyBrand"]))
story.append(Spacer(1, 6))
story.append(stat_row([
    ("10 100", "commandes brutes analysées"),
    ("9 390", "commandes exploitables\naprès nettoyage"),
    ("1 747", "clients actifs"),
    ("6 mois", "période d'analyse"),
], CW / 4 - 3))
story.append(Spacer(1, 16))

# ---------------------------------------------------------------- 2. METHODOLOGIE
story += section("Méthodologie", "2. Qualité des données et nettoyage")
story.append(Paragraph(
    "Le fichier source contenait plusieurs anomalies significatives, corrigées avant analyse pour fiabiliser "
    "les résultats :", styles["BodyBrand"]))
story += bullets([
    "<b>100 commandes en doublon strict</b>, supprimées.",
    "<b>Une ville mal orthographiée</b> (« Kinshassa » → « Kinshasa », 605 lignes corrigées).",
    "<b>Le champ « catégorie » corrompu</b> sur 606 lignes (la valeur « electronique » couvrait en réalité les "
    "4 catégories) — reconstruit à 100 % de façon fiable à partir du nom de produit.",
    "<b>632 prix négatifs</b>, dont 610 valeurs sentinelles exactement égales à -50 (traitées comme manquantes "
    "et imputées par la médiane de leur catégorie), les 22 autres corrigées par valeur absolue.",
    "<b>614 remises négatives</b>, corrigées par valeur absolue.",
    "<b>608 commandes à quantité nulle</b> (aucune vente réelle possible), supprimées.",
    "<b>Incohérence de casse</b> sur le statut des commandes, uniformisée.",
])
story.append(Spacer(1, 6))
story.append(info_box(
    "Faute de coût d'achat (COGS) fourni dans les données, la marge brute est estimée avec des taux assumés "
    "par catégorie (Électronique 15 %, Mode 45 %, Beauté 50 %, Maison 30 %), cohérents avec les standards du "
    "secteur e-commerce.", CW))
story.append(PageBreak())

# ---------------------------------------------------------------- 3. PERFORMANCE GLOBALE
story += section("Performance globale", "3. Les indicateurs clés")
story.append(data_table(
    ["Indicateur", "Valeur"],
    [
        ["Chiffre d'affaires total", "2 496 812 $"],
        ["Profit net estimé", "396 354 $"],
        ["Panier moyen", "270,89 $"],
        ["Taux d'annulation", "1,9 %"],
        ["Taux de retour", "8,1 %"],
    ], [CW * 0.65, CW * 0.35]))
story.append(Spacer(1, 10))
story.append(Image("charts_brand/evolution_mensuelle.png", width=CW, height=CW * 0.42))
story.append(Spacer(1, 10))
story.append(Paragraph(
    "AfriMarket dégage un profit net estimé de 396 k$ sur la période, pour une friction opérationnelle "
    "limitée en moyenne (taux d'annulation de 1,9 %). Le taux de retour global (8,1 %) mérite en revanche "
    "attention : il est très concentré sur une catégorie spécifique, détaillée ci-dessous.", styles["BodyBrand"]))
story.append(PageBreak())

# ---------------------------------------------------------------- 4. CATEGORIES
story += section("Analyse par catégorie", "4. Électronique : moteur de CA... et de retours")
story.append(image_pair("charts_brand/categorie_ca.png", "charts_brand/categorie_retour.png", CW))
story.append(Spacer(1, 12))
story.append(Paragraph(
    "<b>Question stratégique — quelle catégorie doit être priorisée ou optimisée ?</b>", styles["BodyBrand"]))
story.append(Paragraph(
    "L'Électronique génère 1,82 M$ de CA, soit 73 % du CA total de l'entreprise, mais affiche aussi le taux "
    "de retour le plus élevé (15,3 %), près du double de la moyenne globale (8,1 %) et 2 à 5 fois supérieur "
    "aux autres catégories (Mode 7,3 %, Maison 4,9 %, Beauté 2,8 %). C'est donc la catégorie prioritaire à "
    "optimiser : chaque point de taux de retour gagné y a un impact démesuré sur la rentabilité nette compte "
    "tenu de son poids dans le CA. Beauté et Maison, à faible taux de retour, peuvent au contraire être "
    "développées commercialement sans risque additionnel.", styles["BodyBrand"]))
story.append(PageBreak())

# ---------------------------------------------------------------- 5. GEOGRAPHIE
story += section("Analyse géographique", "5. Douala : une anomalie opérationnelle isolée")
story.append(image_pair("charts_brand/villes_ca.png", "charts_brand/villes_annulation.png", CW))
story.append(Spacer(1, 12))
story.append(Paragraph(
    "<b>Question stratégique — où devons-nous investir davantage ?</b>", styles["BodyBrand"]))
story.append(Paragraph(
    "Kinshasa est le premier marché (753 k$ de CA, 119 k$ de profit) avec un taux d'annulation quasi nul "
    "(0,3 %), suivi d'Abidjan et Dakar aux profils tout aussi sains (annulation à 0 %). Ces trois marchés "
    "doivent être consolidés en priorité (stock, budget marketing).", styles["BodyBrand"]))
story.append(alert_box(
    "Alerte opérationnelle — Douala",
    "Taux d'annulation de 12,9 %, contre environ 0 % partout ailleurs. Cet écart anormal signale un "
    "problème local spécifique (logistique, paiement à la livraison, fiabilité du dernier kilomètre) à "
    "corriger avant d'y augmenter le budget marketing, sous peine de gaspiller ce budget en commandes "
    "annulées.", CW))
story.append(PageBreak())

# ---------------------------------------------------------------- 6. MARKETING
story += section("Analyse marketing", "6. Réallouer le budget vers les canaux les plus rentables")
story.append(Image("charts_brand/marketing_roi.png", width=CW, height=CW * 0.5))
story.append(Spacer(1, 8))
story.append(data_table(
    ["Canal", "CA", "Coût marketing", "ROI"],
    [
        ["Email", "527 916 $", "2 349 $", "≈ 224x"],
        ["Google Ads", "663 215 $", "13 159 $", "≈ 49x"],
        ["Instagram Ads", "946 039 $", "37 637 $", "≈ 24x"],
        ["Influenceur", "359 641 $", "16 360 $", "≈ 21x"],
    ], [CW * 0.28, CW * 0.26, CW * 0.26, CW * 0.20]))
story.append(Spacer(1, 8))
story.append(Paragraph(
    "<b>Question stratégique — quel canal mérite plus de budget ?</b> Email a le ROI le plus élevé de très "
    "loin (≈224x) grâce à un coût très faible : ce canal mérite un test de montée en budget. Google Ads "
    "(≈49x) est le meilleur canal parmi ceux à gros volume et doit recevoir la priorité budgétaire à grande "
    "échelle. Instagram Ads, qui consomme le plus gros budget pour le ROI le plus faible des canaux à "
    "volume, doit être optimisé (ciblage, créas) avant tout réinvestissement.", styles["BodyBrand"]))
story.append(PageBreak())

# ---------------------------------------------------------------- 7. CLIENTS
story += section("Analyse clients", "7. Une base fidèle, mais concentrée")
story.append(image_pair("charts_brand/pareto.png", "charts_brand/segmentation.png", CW, aspect=0.75))
story.append(Spacer(1, 12))
story.append(Paragraph(
    "<b>Question stratégique — comment améliorer la rétention ?</b> 1 747 clients actifs, dont 74 % sont "
    "récurrents (plus d'une commande) — un socle de fidélité solide. L'analyse Pareto révèle cependant que "
    "31,5 % des clients génèrent 80 % du chiffre d'affaires : une concentration significative qui expose "
    "l'entreprise si ces clients à forte valeur se détournent. La priorité est un programme de fidélisation "
    "ciblé sur le segment « Argent » pour le faire progresser vers « Or », combiné à une relance automatisée "
    "des clients à commande unique (26 %).", styles["BodyBrand"]))
story.append(PageBreak())

# ---------------------------------------------------------------- 8. RECOMMANDATIONS
story += section("Recommandations", "8. Cinq recommandations stratégiques")
recos = [
    "<b>Corriger la qualité de la donnée à la source</b> (catégorie, prix sentinelle -50) via des contrôles "
    "de validation à la saisie de commande.",
    "<b>Réallouer le budget marketing vers Email et Google Ads</b> (ROI le plus élevé) et revoir en "
    "profondeur le ciblage d'Instagram Ads.",
    "<b>Auditer en priorité la qualité produit de l'Électronique</b> (73 % du CA, taux de retour double de "
    "la moyenne).",
    "<b>Enquêter immédiatement sur l'anomalie logistique de Douala</b> avant d'y investir davantage, et "
    "consolider l'investissement sur Kinshasa, Abidjan et Dakar.",
    "<b>Lancer un programme de fidélisation ciblé sur le segment « Argent »</b> et une relance des clients à "
    "commande unique, pour réduire la dépendance aux 31,5 % de clients qui portent 80 % du CA.",
]
for i, r in enumerate(recos, 1):
    row = Table([[Paragraph(str(i), ParagraphStyle("num", fontName="Helvetica-Bold", fontSize=14,
                                                     textColor=colors.white, alignment=TA_CENTER)),
                  Paragraph(r, styles["BodyBrand"])]],
                colWidths=[1.1 * cm, CW - 1.1 * cm])
    row.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (0, 0), NAVY),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("ALIGN", (0, 0), (0, 0), "CENTER"),
        ("TOPPADDING", (0, 0), (-1, -1), 8),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 8),
        ("LEFTPADDING", (1, 0), (1, 0), 10),
    ]))
    story.append(row)
    story.append(Spacer(1, 6))
story.append(PageBreak())

# ---------------------------------------------------------------- 9. CONCLUSION
story += section("Conclusion", "9. Conclusion business orientée action")
story.append(Paragraph(
    "Avec 2,50 M$ de CA et 396 k$ de profit net estimé sur 6 mois, AfriMarket a un modèle rentable mais "
    "concentré sur des risques identifiables : 73 % du CA dépend d'une seule catégorie (Électronique) qui "
    "est aussi la plus sujette aux retours (15,3 %), une ville (Douala) présente une anomalie opérationnelle "
    "isolée (12,9 % d'annulation), le budget marketing est mal réparti au regard du ROI réel par canal, et "
    "31,5 % des clients portent 80 % du chiffre d'affaires.", styles["BodyBrand"]))
story.append(Spacer(1, 6))
story.append(Paragraph("Feuille de route à 30 / 60 / 90 jours", styles["H2Brand"]))
story += bullets([
    "<b>30 jours</b> : corriger les bugs de saisie (catégorie, prix sentinelle) ; réallouer une première "
    "tranche de budget d'Instagram Ads vers Email/Google Ads ; ouvrir une enquête opérationnelle sur Douala.",
    "<b>60 jours</b> : lancer l'audit qualité produit sur l'Électronique et le programme de fidélisation "
    "ciblé sur le segment Argent.",
    "<b>90 jours</b> : ré-exécuter l'analyse sur les données à jour pour mesurer l'impact des actions "
    "engagées (taux de retour Électronique, taux d'annulation Douala, ROI par canal).",
])

# ---------------------------------------------------------------- Build
def on_page(canv, doc):
    if doc.page == 1:
        cover_only(canv, doc)
    else:
        header_footer(canv, doc)


doc = SimpleDocTemplate(
    "Rapport_AfriMarket.pdf", pagesize=A4,
    leftMargin=2 * cm, rightMargin=2 * cm, topMargin=2.0 * cm, bottomMargin=1.8 * cm,
    title="AfriMarket — Rapport d'Analyse Stratégique",
)
doc.build(story, onFirstPage=on_page, onLaterPages=on_page)
print("Rapport PDF généré : Rapport_AfriMarket.pdf")
