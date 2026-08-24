import nbformat

nb = nbformat.read('analyse_afrimarket.ipynb', as_version=4)

OLD_CATEGORIE = """**Question stratégique — Quelle catégorie doit être priorisée ou optimisée ?**

`Électronique` génère le CA le plus élevé grâce à un prix moyen élevé, mais avec la marge en % la plus faible (15 %) et un poids important en valeur absolue de la marge malgré ce taux réduit. `Mode` et `Beauté` affichent de meilleurs taux de marge. La catégorie à surveiller est celle qui combine **CA élevé et taux de retour élevé** (voir tableau `cat_stats` ci-dessus) : c'est elle qui pénalise le plus la rentabilité nette et mérite un plan d'action qualité produit / description / taille en priorité."""

NEW_CATEGORIE = """**Question stratégique — Quelle catégorie doit être priorisée ou optimisée ?**

`Électronique` génère 1,82 M$ de CA, soit 73 % du CA total de l'entreprise (1,82 M$ / 2,50 M$), mais affiche aussi le taux de retour le plus élevé (15,3 %), presque le double de la moyenne globale (8,1 %) et 2 à 5 fois plus que les autres catégories (`Mode` 7,3 %, `Maison` 4,9 %, `Beauté` 2,8 %). C'est donc la catégorie prioritaire à optimiser : chaque point de taux de retour gagné sur l'Électronique a un impact financier démesuré vu son poids dans le CA. `Beauté` et `Maison`, à taux de retour faible, peuvent au contraire être poussées commercialement sans risque additionnel."""

OLD_VILLE = """**Question stratégique — Où devons-nous investir davantage ?**

Les villes combinant un CA élevé, un profit élevé et un faible taux d'annulation (voir `ville_stats`) sont les marchés à consolider en priorité avec plus de stock et de budget marketing. Les villes à CA plus faible mais en forte croissance mensuelle (heatmap verte en fin de période) représentent des marchés émergents à tester avec un budget mesuré, tandis qu'un taux d'annulation élevé signale un problème logistique local (délais, paiement à la livraison) à corriger avant d'investir davantage."""

NEW_VILLE = """**Question stratégique — Où devons-nous investir davantage ?**

`Kinshasa` est le premier marché (753 k$ de CA, 119 k$ de profit) avec un taux d'annulation quasi nul (0,3 %) : c'est le marché à consolider en priorité (stock, budget marketing). `Abidjan` et `Dakar` suivent avec des profils sains similaires (taux d'annulation à 0 %).

Alerte opérationnelle : `Douala` affiche un taux d'annulation de 12,9 %, alors que toutes les autres villes sont proches de 0 % — un écart anormal qui pointe vers un problème local spécifique (logistique, paiement à la livraison, ou fiabilité du dernier kilomètre) à corriger avant d'augmenter le budget marketing sur cette ville, sous peine de gaspiller ce budget en commandes annulées."""

OLD_CANAL = """**Question stratégique — Quel canal mérite plus de budget ? Lequel doit être optimisé ou réduit ?**

Le canal avec le **ROI le plus élevé** (tableau `canal_stats`, trié par ROI décroissant) mérite un budget additionnel prioritaire : chaque dollar dépensé y génère le meilleur retour. À l'inverse, le canal en bas du classement — surtout s'il combine ROI faible **et** taux de rétention faible — doit être réduit ou entièrement revu (ciblage, créa, offre) avant d'y remettre du budget."""

NEW_CANAL = """**Question stratégique — Quel canal mérite plus de budget ? Lequel doit être optimisé ou réduit ?**

`Email` a le ROI le plus élevé de très loin (environ 224x) : 527 k$ de CA généré pour seulement 2 349 $ de coût marketing. Même si ce canal a un plafond de volume plus bas, son efficacité extrême justifie d'y tester un budget nettement plus élevé pour vérifier si le ROI se maintient à plus grande échelle. `Google Ads` (ROI environ 49x) est le meilleur canal parmi ceux à gros volume et mérite la priorité d'augmentation de budget à grande échelle. `Instagram Ads`, qui consomme le plus gros budget (37 600 $) pour un ROI plus modeste (environ 24x), est le canal à optimiser (ciblage, créas) plutôt qu'à financer davantage tel quel."""

OLD_CLIENT = """**Question stratégique — Comment améliorer la rétention ?**

Avec un pourcentage de clients récurrents mesuré ci-dessus et une concentration Pareto marquée (une minorité de clients « Or » porte une part disproportionnée du CA), la priorité est un programme de fidélisation ciblé sur les clients « Argent » à fort potentiel pour les faire progresser vers « Or », combiné à une relance automatisée après un premier achat pour réduire le taux de clients à commande unique."""

NEW_CLIENT = """**Question stratégique — Comment améliorer la rétention ?**

74 % des clients sont déjà récurrents (plus d'1 commande), un socle de fidélité solide. Mais la courbe de Pareto montre que 31,5 % des clients génèrent 80 % du CA : une concentration significative qui expose l'entreprise si ces clients à forte valeur se détournent. La priorité est un programme de fidélisation ciblé sur le segment « Argent » (juste en dessous des meilleurs clients) pour le faire progresser vers « Or », combiné à une relance automatisée des 26 % de clients à commande unique pour élargir la base récurrente plutôt que de dépendre d'un noyau réduit de gros clients."""

NEW_RECOS = """## 5. Recommandations stratégiques

1. **Corriger la qualité de la donnée à la source** — le champ `categorie` (606 lignes corrompues) et le prix (610 valeurs sentinelles -50) montrent des bugs de saisie/capture récurrents ; un contrôle de validation à l'enregistrement de la commande éviterait de perdre du temps analyste et fiabiliserait le reporting.
2. **Réallouer le budget marketing vers `Email` et `Google Ads`** (ROI environ 224x et 49x) et revoir en profondeur le ciblage/créas d'`Instagram Ads` (37 600 $ de budget pour un ROI environ 24x, le plus faible retour par dollar dépensé parmi les canaux à gros volume).
3. **Auditer en priorité la qualité produit de la catégorie `Électronique`** (73 % du CA total mais taux de retour de 15,3 %, le double de la moyenne) : fiches produit, descriptions, retours qualité fournisseur.
4. **Enquêter immédiatement sur l'anomalie logistique de `Douala`** (12,9 % de taux d'annulation contre environ 0 % partout ailleurs) avant d'y investir plus de budget marketing, et consolider l'investissement sur `Kinshasa`, `Abidjan` et `Dakar`, marchés au CA élevé et à l'exécution fiable (annulations quasi nulles).
5. **Lancer un programme de fidélisation ciblé sur le segment « Argent »** et une relance automatisée des clients à commande unique, pour réduire la dépendance aux 31,5 % de clients qui génèrent 80 % du CA (concentration Pareto)."""

NEW_CONCLUSION = """## Conclusion business orientée action

Avec 2,50 M$ de CA et 396 k$ de profit net estimé sur 6 mois, AfriMarket a un modèle rentable mais concentré sur des risques identifiables : 73 % du CA dépend d'une seule catégorie (Électronique) qui est aussi la plus sujette aux retours (15,3 %), une ville (Douala) présente une anomalie opérationnelle isolée (12,9 % d'annulation), le budget marketing est mal réparti au regard du ROI réel par canal, et 31,5 % des clients portent 80 % du chiffre d'affaires.

Prochaines étapes recommandées à 30/60/90 jours :
- 30 jours : corriger les bugs de saisie à la source (catégorie, prix sentinelle) ; réallouer une première tranche de budget d'Instagram Ads vers Email/Google Ads ; ouvrir une enquête opérationnelle sur Douala.
- 60 jours : lancer l'audit qualité produit sur l'Électronique et le programme de fidélisation ciblé sur le segment Argent.
- 90 jours : ré-exécuter ce notebook sur les données à jour pour mesurer l'impact des actions engagées (évolution du taux de retour Électronique, du taux d'annulation Douala, et du ROI par canal)."""

count = 0
for cell in nb.cells:
    if cell.cell_type != 'markdown':
        continue
    if cell.source == OLD_CATEGORIE:
        cell.source = NEW_CATEGORIE; count += 1
    elif cell.source == OLD_VILLE:
        cell.source = NEW_VILLE; count += 1
    elif cell.source == OLD_CANAL:
        cell.source = NEW_CANAL; count += 1
    elif cell.source == OLD_CLIENT:
        cell.source = NEW_CLIENT; count += 1
    elif cell.source.startswith("## 5. Recommandations strat"):
        cell.source = NEW_RECOS; count += 1
    elif cell.source.startswith("## Conclusion business"):
        cell.source = NEW_CONCLUSION; count += 1

print("Cellules remplacées:", count)
nbformat.write(nb, 'analyse_afrimarket.ipynb')
print("OK")
