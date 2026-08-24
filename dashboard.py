"""Dashboard interactif AfriMarket — Streamlit.

Lancer avec : streamlit run dashboard.py
"""
import pandas as pd
import numpy as np
import streamlit as st
import plotly.express as px

st.set_page_config(page_title="AfriMarket — Dashboard Analyse", layout="wide", page_icon="📊")


@st.cache_data
def load_data():
    df = pd.read_csv("df_clean.csv")
    df["date_commande"] = pd.to_datetime(df["date_commande"])
    return df


df = load_data()

st.title("📊 AfriMarket — Dashboard d'analyse commerciale")
st.caption("Données nettoyées (`df_clean`) — 6 mois d'activité, juillet à décembre 2025.")

# ---------------------------------------------------------------- Sidebar filters
st.sidebar.header("Filtres")

villes = sorted(df["ville"].unique())
categories = sorted(df["categorie"].unique())
canaux = sorted(df["canal_marketing"].unique())
statuts = sorted(df["statut_commande"].unique())

f_villes = st.sidebar.multiselect("Ville", villes, default=villes)
f_categories = st.sidebar.multiselect("Catégorie", categories, default=categories)
f_canaux = st.sidebar.multiselect("Canal marketing", canaux, default=canaux)
f_statuts = st.sidebar.multiselect("Statut de commande", statuts, default=statuts)

date_min, date_max = df["date_commande"].min(), df["date_commande"].max()
f_dates = st.sidebar.date_input(
    "Période", value=(date_min, date_max), min_value=date_min, max_value=date_max
)

mask = (
    df["ville"].isin(f_villes)
    & df["categorie"].isin(f_categories)
    & df["canal_marketing"].isin(f_canaux)
    & df["statut_commande"].isin(f_statuts)
)
if isinstance(f_dates, tuple) and len(f_dates) == 2:
    mask &= (df["date_commande"] >= pd.Timestamp(f_dates[0])) & (
        df["date_commande"] <= pd.Timestamp(f_dates[1])
    )

dff = df[mask].copy()
dff_valid = dff[dff["statut_commande"] != "Annulée"]

if dff.empty:
    st.warning("Aucune donnée pour les filtres sélectionnés.")
    st.stop()

# ---------------------------------------------------------------- KPIs
st.subheader("Indicateurs clés")

ca_total = dff["chiffre_affaires"].sum()
profit_total = dff["profit_net"].sum()
panier_moyen = (
    dff_valid["chiffre_affaires"].sum() / dff_valid["id_commande"].nunique()
    if dff_valid["id_commande"].nunique() > 0
    else 0
)
taux_annulation = (dff["statut_commande"] == "Annulée").mean()
taux_retour = (dff["statut_commande"] == "Retournée").mean()

c1, c2, c3, c4, c5 = st.columns(5)
c1.metric("CA total", f"{ca_total:,.0f} $")
c2.metric("Profit net estimé", f"{profit_total:,.0f} $")
c3.metric("Panier moyen", f"{panier_moyen:,.2f} $")
c4.metric("Taux d'annulation", f"{taux_annulation:.1%}")
c5.metric("Taux de retour", f"{taux_retour:.1%}")

st.divider()

# ---------------------------------------------------------------- Tabs
tab_cat, tab_geo, tab_mkt, tab_client = st.tabs(
    ["📦 Catégories", "🌍 Villes", "📣 Marketing", "👥 Clients"]
)

with tab_cat:
    col1, col2 = st.columns(2)
    cat_stats = (
        dff.groupby("categorie")
        .agg(
            ca=("chiffre_affaires", "sum"),
            marge=("marge_brute", "sum"),
            taux_retour=("indicateur_retour", "mean"),
            nb_commandes=("id_commande", "count"),
        )
        .reset_index()
        .sort_values("ca", ascending=False)
    )
    with col1:
        fig = px.bar(cat_stats, x="categorie", y="ca", color="categorie", title="CA par catégorie")
        st.plotly_chart(fig, use_container_width=True)
    with col2:
        fig = px.bar(
            cat_stats, x="categorie", y="taux_retour", color="categorie",
            title="Taux de retour par catégorie", labels={"taux_retour": "Taux de retour"}
        )
        fig.update_yaxes(tickformat=".0%")
        st.plotly_chart(fig, use_container_width=True)

    evol_cat = dff.groupby([dff["date_commande"].dt.to_period("M").astype(str), "categorie"])[
        "chiffre_affaires"
    ].sum().reset_index().rename(columns={"date_commande": "mois"})
    fig = px.line(evol_cat, x="mois", y="chiffre_affaires", color="categorie", markers=True,
                  title="Évolution mensuelle du CA par catégorie")
    st.plotly_chart(fig, use_container_width=True)
    st.dataframe(cat_stats.style.format({"ca": "{:,.0f}", "marge": "{:,.0f}", "taux_retour": "{:.1%}"}),
                 use_container_width=True)

with tab_geo:
    ville_stats = (
        dff.groupby("ville")
        .agg(
            ca=("chiffre_affaires", "sum"),
            profit=("profit_net", "sum"),
            taux_annulation=("statut_commande", lambda s: (s == "Annulée").mean()),
            nb_commandes=("id_commande", "count"),
        )
        .reset_index()
        .sort_values("ca", ascending=False)
    )
    col1, col2 = st.columns(2)
    with col1:
        fig = px.bar(ville_stats, x="ville", y="ca", color="ville", title="CA par ville")
        st.plotly_chart(fig, use_container_width=True)
    with col2:
        fig = px.bar(
            ville_stats, x="ville", y="taux_annulation", color="ville",
            title="Taux d'annulation par ville", labels={"taux_annulation": "Taux d'annulation"}
        )
        fig.update_yaxes(tickformat=".0%")
        st.plotly_chart(fig, use_container_width=True)

    croissance = dff.groupby([dff["date_commande"].dt.to_period("M").astype(str), "ville"])[
        "chiffre_affaires"
    ].sum().reset_index().rename(columns={"date_commande": "mois"})
    croissance["croissance_pct"] = croissance.groupby("ville")["chiffre_affaires"].pct_change() * 100
    fig = px.density_heatmap(
        croissance, x="mois", y="ville", z="croissance_pct", color_continuous_scale="RdYlGn",
        title="Croissance mensuelle du CA par ville (%)", histfunc="avg"
    )
    st.plotly_chart(fig, use_container_width=True)
    st.dataframe(
        ville_stats.style.format({"ca": "{:,.0f}", "profit": "{:,.0f}", "taux_annulation": "{:.1%}"}),
        use_container_width=True,
    )

with tab_mkt:
    canal_stats = (
        dff.groupby("canal_marketing")
        .agg(ca=("chiffre_affaires", "sum"), cout_marketing=("cout_marketing", "sum"))
        .reset_index()
    )
    canal_stats["roi"] = (canal_stats["ca"] - canal_stats["cout_marketing"]) / canal_stats["cout_marketing"]
    clients_par_canal = dff.groupby("canal_marketing")["id_client"].nunique()
    clients_recur_canal = (
        dff[dff["nombre_commandes_par_client"] > 1].groupby("canal_marketing")["id_client"].nunique()
    )
    canal_stats["taux_retention"] = canal_stats["canal_marketing"].map(clients_recur_canal) / canal_stats[
        "canal_marketing"
    ].map(clients_par_canal)
    canal_stats = canal_stats.sort_values("roi", ascending=False)

    col1, col2, col3 = st.columns(3)
    with col1:
        fig = px.bar(canal_stats, x="canal_marketing", y="ca", color="canal_marketing", title="CA par canal")
        st.plotly_chart(fig, use_container_width=True)
    with col2:
        fig = px.bar(canal_stats, x="canal_marketing", y="roi", color="canal_marketing", title="ROI par canal")
        st.plotly_chart(fig, use_container_width=True)
    with col3:
        fig = px.bar(
            canal_stats, x="canal_marketing", y="taux_retention", color="canal_marketing",
            title="Taux de rétention par canal"
        )
        fig.update_yaxes(tickformat=".0%")
        st.plotly_chart(fig, use_container_width=True)
    st.dataframe(
        canal_stats.style.format(
            {"ca": "{:,.0f}", "cout_marketing": "{:,.0f}", "roi": "{:.1f}x", "taux_retention": "{:.1%}"}
        ),
        use_container_width=True,
    )

with tab_client:
    nb_clients = dff["id_client"].nunique()
    pct_recurrents = (dff.groupby("id_client")["id_commande"].nunique() > 1).mean()

    col1, col2 = st.columns(2)
    col1.metric("Nombre total de clients", f"{nb_clients:,}")
    col2.metric("% clients récurrents", f"{pct_recurrents:.1%}")

    ca_client = dff.groupby("id_client")["chiffre_affaires"].sum().sort_values(ascending=False)
    cum_pct_ca = ca_client.cumsum() / ca_client.sum()
    cum_pct_clients = np.arange(1, len(ca_client) + 1) / len(ca_client) * 100

    pareto_df = pd.DataFrame({"pct_clients": cum_pct_clients, "pct_ca": cum_pct_ca.values * 100})
    fig = px.line(pareto_df, x="pct_clients", y="pct_ca", title="Courbe de Pareto — Concentration du CA par client")
    fig.add_hline(y=80, line_dash="dash", line_color="red")
    fig.update_xaxes(title="% des clients (triés par CA décroissant)")
    fig.update_yaxes(title="% du CA cumulé")
    st.plotly_chart(fig, use_container_width=True)

    st.subheader("Top 10 clients")
    top10 = ca_client.head(10).reset_index()
    top10.columns = ["id_client", "chiffre_affaires_total"]
    st.dataframe(top10.style.format({"chiffre_affaires_total": "{:,.2f}"}), use_container_width=True)

    st.subheader("Segmentation par valeur vie client (CLV)")
    clv_client = dff.groupby("id_client")["valeur_vie_client"].first()
    if clv_client.nunique() >= 3:
        segments = pd.qcut(clv_client, q=3, labels=["Bronze", "Argent", "Or"])
        seg_counts = segments.value_counts().reindex(["Bronze", "Argent", "Or"]).reset_index()
        seg_counts.columns = ["segment", "nb_clients"]
        fig = px.bar(seg_counts, x="segment", y="nb_clients", color="segment", title="Répartition des segments clients")
        st.plotly_chart(fig, use_container_width=True)
    else:
        st.info("Pas assez de clients distincts dans la sélection pour segmenter.")

st.divider()
with st.expander("Voir les données filtrées (df_clean)"):
    st.dataframe(dff, use_container_width=True)
