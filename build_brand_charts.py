"""Génère les graphiques aux couleurs de la charte AfriMarket, réutilisés dans le PPTX et le PDF."""
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import matplotlib.ticker as mticker
from brand import NAVY_HEX, CYAN_HEX, CATEGORICAL, TEXT_DARK_HEX, ALERT_HEX, GRAY_BG_HEX

plt.rcParams.update({
    "font.family": "Segoe UI",
    "text.color": TEXT_DARK_HEX,
    "axes.edgecolor": "#D5D9E3",
    "axes.labelcolor": TEXT_DARK_HEX,
    "xtick.color": TEXT_DARK_HEX,
    "ytick.color": TEXT_DARK_HEX,
    "axes.spines.top": False,
    "axes.spines.right": False,
    "figure.facecolor": "white",
    "axes.facecolor": "white",
    "savefig.facecolor": "white",
})

df = pd.read_csv("df_clean.csv")
df["date_commande"] = pd.to_datetime(df["date_commande"])
OUT = "charts_brand/"
import os
os.makedirs(OUT, exist_ok=True)


def style_axes(ax):
    ax.grid(axis="y", color="#E4E8F0", linewidth=0.8, zorder=0)
    ax.set_axisbelow(True)


def savefig(fig, name):
    fig.tight_layout()
    fig.savefig(f"{OUT}{name}", dpi=200, bbox_inches="tight")
    plt.close(fig)


# ---------------------------------------------------------------- Catégories
cat_stats = df.groupby("categorie").agg(
    ca=("chiffre_affaires", "sum"), marge=("marge_brute", "sum"),
    taux_retour=("indicateur_retour", "mean")
).sort_values("ca", ascending=False)

fig, ax = plt.subplots(figsize=(7, 4))
bars = ax.bar(cat_stats.index, cat_stats["ca"] / 1000, color=[NAVY_HEX, CYAN_HEX, "#5C7AEA", "#8FD9F5"])
ax.set_ylabel("Chiffre d'affaires (k$)")
ax.set_title("Chiffre d'affaires par catégorie", fontsize=13, fontweight="bold", color=NAVY_HEX, loc="left")
for b in bars:
    ax.annotate(f"{b.get_height():,.0f} k$", (b.get_x() + b.get_width() / 2, b.get_height()),
                ha="center", va="bottom", fontsize=9, fontweight="bold")
style_axes(ax)
savefig(fig, "categorie_ca.png")

fig, ax = plt.subplots(figsize=(7, 4))
order = cat_stats.sort_values("taux_retour", ascending=False)
colors = [ALERT_HEX if v == order["taux_retour"].max() else "#B7C0E8" for v in order["taux_retour"]]
bars = ax.bar(order.index, order["taux_retour"] * 100, color=colors)
ax.set_ylabel("Taux de retour (%)")
ax.set_title("Taux de retour par catégorie", fontsize=13, fontweight="bold", color=NAVY_HEX, loc="left")
for b in bars:
    ax.annotate(f"{b.get_height():.1f}%", (b.get_x() + b.get_width() / 2, b.get_height()),
                ha="center", va="bottom", fontsize=9, fontweight="bold")
style_axes(ax)
savefig(fig, "categorie_retour.png")

# ---------------------------------------------------------------- Évolution mensuelle
evol = df.groupby(df["date_commande"].dt.to_period("M").astype(str))["chiffre_affaires"].sum() / 1000
fig, ax = plt.subplots(figsize=(9, 4))
ax.plot(evol.index, evol.values, color=NAVY_HEX, linewidth=2.5, marker="o", markerfacecolor=CYAN_HEX,
        markeredgecolor=NAVY_HEX, markersize=8)
ax.fill_between(evol.index, evol.values, color=CYAN_HEX, alpha=0.10)
ax.set_ylabel("Chiffre d'affaires (k$)")
ax.set_title("Évolution mensuelle du chiffre d'affaires", fontsize=13, fontweight="bold", color=NAVY_HEX, loc="left")
style_axes(ax)
savefig(fig, "evolution_mensuelle.png")

# ---------------------------------------------------------------- Villes
ville_stats = df.groupby("ville").agg(
    ca=("chiffre_affaires", "sum"),
    taux_annulation=("statut_commande", lambda s: (s == "Annulée").mean())
).sort_values("ca", ascending=False)

fig, ax = plt.subplots(figsize=(9, 4.2))
bars = ax.bar(ville_stats.index, ville_stats["ca"] / 1000, color=NAVY_HEX)
ax.set_ylabel("Chiffre d'affaires (k$)")
ax.set_title("Chiffre d'affaires par ville", fontsize=13, fontweight="bold", color=NAVY_HEX, loc="left")
plt.setp(ax.get_xticklabels(), rotation=25, ha="right")
style_axes(ax)
savefig(fig, "villes_ca.png")

fig, ax = plt.subplots(figsize=(9, 4.2))
order_v = ville_stats.sort_values("taux_annulation", ascending=False)
colors = [ALERT_HEX if v > 0.05 else "#B7C0E8" for v in order_v["taux_annulation"]]
bars = ax.bar(order_v.index, order_v["taux_annulation"] * 100, color=colors)
for b in bars:
    if b.get_height() > 1:
        ax.annotate(f"{b.get_height():.1f}%", (b.get_x() + b.get_width() / 2, b.get_height()),
                    ha="center", va="bottom", fontsize=9, fontweight="bold")
ax.set_ylabel("Taux d'annulation (%)")
ax.set_title("Taux d'annulation par ville — anomalie à Douala", fontsize=13, fontweight="bold", color=NAVY_HEX, loc="left")
plt.setp(ax.get_xticklabels(), rotation=25, ha="right")
style_axes(ax)
savefig(fig, "villes_annulation.png")

# ---------------------------------------------------------------- Marketing
canal_stats = df.groupby("canal_marketing").agg(ca=("chiffre_affaires", "sum"), cout=("cout_marketing", "sum")).reset_index()
canal_stats["roi"] = (canal_stats["ca"] - canal_stats["cout"]) / canal_stats["cout"]
canal_stats = canal_stats.sort_values("roi", ascending=False)

fig, ax = plt.subplots(figsize=(8, 4.2))
bars = ax.bar(canal_stats["canal_marketing"], canal_stats["roi"], color=[NAVY_HEX, CYAN_HEX, "#5C7AEA", "#8FD9F5"])
ax.set_ylabel("ROI (x fois le coût investi)")
ax.set_title("ROI marketing par canal", fontsize=13, fontweight="bold", color=NAVY_HEX, loc="left")
for b in bars:
    ax.annotate(f"{b.get_height():.0f}x", (b.get_x() + b.get_width() / 2, b.get_height()),
                ha="center", va="bottom", fontsize=9, fontweight="bold")
style_axes(ax)
savefig(fig, "marketing_roi.png")

# ---------------------------------------------------------------- Pareto clients
ca_client = df.groupby("id_client")["chiffre_affaires"].sum().sort_values(ascending=False)
cum_pct_ca = ca_client.cumsum() / ca_client.sum() * 100
cum_pct_clients = np.arange(1, len(ca_client) + 1) / len(ca_client) * 100

fig, ax = plt.subplots(figsize=(7, 4.5))
ax.plot(cum_pct_clients, cum_pct_ca, color=NAVY_HEX, linewidth=2.5)
ax.fill_between(cum_pct_clients, cum_pct_ca, color=CYAN_HEX, alpha=0.12)
ax.axhline(80, color=ALERT_HEX, linestyle="--", linewidth=1.2)
pct80 = (cum_pct_ca <= 80).mean() * 100
ax.axvline(pct80, color=ALERT_HEX, linestyle="--", linewidth=1.2)
ax.annotate(f"{pct80:.1f}% des clients\n= 80% du CA", xy=(pct80, 80), xytext=(pct80 + 12, 55),
            fontsize=10, fontweight="bold", color=ALERT_HEX,
            arrowprops=dict(arrowstyle="->", color=ALERT_HEX))
ax.set_xlabel("% des clients (triés par CA décroissant)")
ax.set_ylabel("% du CA cumulé")
ax.set_title("Concentration du chiffre d'affaires (Pareto)", fontsize=13, fontweight="bold", color=NAVY_HEX, loc="left")
style_axes(ax)
savefig(fig, "pareto.png")

# ---------------------------------------------------------------- Segmentation
clv_client = df.groupby("id_client")["valeur_vie_client"].first()
segments = pd.qcut(clv_client, q=3, labels=["Bronze", "Argent", "Or"])
seg_counts = segments.value_counts().reindex(["Bronze", "Argent", "Or"])

fig, ax = plt.subplots(figsize=(6, 4.2))
bars = ax.bar(seg_counts.index, seg_counts.values, color=["#8d6e63", "#B7C0E8", CYAN_HEX])
for b in bars:
    ax.annotate(f"{int(b.get_height())}", (b.get_x() + b.get_width() / 2, b.get_height()),
                ha="center", va="bottom", fontsize=9, fontweight="bold")
ax.set_ylabel("Nombre de clients")
ax.set_title("Segmentation clients (valeur vie client)", fontsize=13, fontweight="bold", color=NAVY_HEX, loc="left")
style_axes(ax)
savefig(fig, "segmentation.png")

print("Graphiques de marque générés dans charts_brand/")
