# Hypothèses des prévisions et des simulations

Ce document décrit ce que l'application affiche comme **fait**, **estimation** ou **recommandation**,
et les règles de calcul appliquées. Toutes les projections sont indicatives et ne constituent pas une garantie.

## Trois catégories d'informations

| Type | Définition | Exemple |
|---|---|---|
| Fait | Calculé sur les opérations enregistrées | « Solde actuel : 1 240,00 MAD » |
| Planifié | Opération future connue, saisie par l'utilisateur | Facture à payer le 12 du mois |
| Estimation | Projection reposant sur une hypothèse | « Solde prévu à 30 jours : 980,00 MAD » |

## Solde actuel (fait)

Solde = somme des revenus enregistrés − somme des dépenses enregistrées, jusqu'à la date du jour (incluse).
Les opérations datées dans le futur ne peuvent pas être enregistrées comme transactions : elles doivent être planifiées.

## Dépenses courantes (hypothèse)

- Moyenne quotidienne des dépenses enregistrées sur les **30 derniers jours** (ou depuis la première opération si l'historique est plus court).
- Divisée par le nombre de jours d'historique disponibles, plafonné à 30.
- Appliquée **chaque jour** de l'horizon de projection.
- **Minimum requis : 7 jours d'historique.** En dessous, aucune dépense courante n'est estimée et la projection ne contient que les opérations planifiées. L'application l'indique.

## Opérations planifiées (planifié)

- Seules les opérations au statut « planifiée » sont prises en compte. Les opérations « réalisée » ou « annulée » sont ignorées.
- Chaque opération est appliquée à sa date prévue, si elle se situe dans l'horizon.
- Une opération dont la date est **dépassée** est ramenée au **lendemain** (elle n'a pas encore été enregistrée comme réalisée).
- Marquer une opération comme réalisée crée une transaction réelle, datée au plus tard aujourd'hui.

## Revenus non planifiés

Non prévus. La projection ne suppose aucun revenu qui n'a pas été planifié.

## Niveau de fiabilité

| Historique disponible | Fiabilité affichée |
|---|---|
| 30 jours ou plus | Élevée |
| 7 à 29 jours | Moyenne |
| Moins de 7 jours | Faible |

## Limites connues

- Pas de saisonnalité, pas d'imprévus, pas de frais bancaires, pas d'inflation.
- Les dépenses courantes sont moyennées : une grosse dépense ponctuelle non planifiée n'est pas anticipée.
- Les intérêts, impôts et prélèvements automatiques non saisis ne sont pas pris en compte.

## Simulations

Une simulation calcule deux projections, avec et sans le scénario, **sans jamais écrire en base**.

| Scénario | Effet calculé |
|---|---|
| Acheter un produit | Dépense unique à la date choisie |
| Recevoir un revenu | Revenu unique à la date choisie |
| Réduire une catégorie | Dépense courante de la catégorie réduite du pourcentage choisi (moyenne 30 jours) |
| Retarder un encaissement | L'encaissement planifié est déplacé à une nouvelle date (il n'est pas dupliqué) |
| Ajouter un paiement fournisseur | Dépense unique à la date choisie |

Les simulations sont temporaires. Pour les conserver, il faut ajouter explicitement l'opération à la planification.

## Activité professionnelle : trois indicateurs distincts

| Indicateur | Définition | Période |
|---|---|---|
| Chiffre d'affaires | Encaissements enregistrés dans les catégories « Ventes » et « Encaissements clients » | 30 derniers jours |
| Bénéfice estimé | Chiffre d'affaires − charges enregistrées (toutes dépenses) | 30 derniers jours |
| Trésorerie | Solde des liquidités : revenus − dépenses enregistrés | Actuelle, puis projetée |

Le chiffre d'affaires et le bénéfice sont des approximations **sur base de trésorerie** : sans module de facturation,
une facture émise mais non encaissée n'est pas comptée. Les factures clients à recevoir et fournisseurs à payer
sont les opérations planifiées de l'horizon.

## Alertes

- **Risque de solde négatif / trésorerie insuffisante** : premier jour où la projection passe sous zéro.
- **Budget dépassé** (fait) : dépenses réelles supérieures au montant prévu.
- **Budget proche de la limite** (fait) : au moins 80 % consommés.
- **Dépenses en hausse** (fait) : au moins +20 % par rapport à la période précédente.

## Comparaison de périodes

- « Ce mois » est comparé au même nombre de jours du mois précédent (ex. 1 au 16 octobre vs 1 au 16 septembre).
- « Mois précédent » est comparé au mois d'avant.
- Les autres périodes sont comparées à la période de même durée qui les précède.
- Si la référence est nulle, aucune variation en pourcentage n'est affichée.

## Montants

Tous les calculs se font en centimes entiers. Les arrondis, lorsqu'ils sont nécessaires (moyennes, mensualités d'objectifs),
sont explicites : la mensualité d'un objectif est arrondie au centime supérieur pour ne pas sous-estimer l'effort.

## Carte interne Floussi (e-wallet)

La carte interne Floussi est **séparée** des transactions budgétaires : son solde et ses
mouvements ne modifient ni le solde actuel ni les prévisions. L'assistant peut les consulter,
mais les présente comme un indicateur distinct.

| Règle | Valeur |
|---|---|
| Première émission | Offerte (0 MAD) |
| Frais de tenue | 5 MAD par mois, à partir du 2e mois |
| Validité | 5 ans à partir de la date d'émission |
| Recharge | PayPal simulée, montant en MAD, aucun paiement réel |
| Achats | Boutique interne fictive, débit du solde interne |

Le mois d'émission est offert. Les frais sont calculés par mois calendaire à partir du
premier jour du mois suivant l'émission. Ils sont **simulés** : ils sont débités du solde
interne si celui-ci est suffisant, et aucun prélèvement bancaire réel n'est effectué. Un
paiement de frais enregistre la dernière échéance réglée pour ne pas facturer deux fois le
même mois.

## Recherche web de prix

L'assistant peut rechercher des prix sur le web pour un produit. Les résultats sont des
**données externes non fiables** : ils sont présentés comme des indices, avec leur source,
et ne constituent ni une garantie de prix ni une recommandation d'achat. Le prix total
(livraison, disponibilité, fiabilité du vendeur) doit être vérifié avant tout achat.

L'assistant peut aussi effectuer une **recherche web générale** (actualité, définition, adresse,
comparaison) via l'outil `search_web`. Les sources consultées sont ajoutées automatiquement à la
réponse sous forme de liens, afin de ne pas dépendre de ce que le modèle choisit de citer.
Si la page de résultats principale ne renvoie rien (blocage intermittent), un endpoint de secours
plus léger est utilisé ; en cas d'échec des deux, l'assistant l'indique clairement.

Des **photos réelles du produit** sont ajoutées à partir d'une recherche d'images sur le web
(Bing Images, sans clé API). Chaque vignette est cliquable et renvoie vers la page d'origine :
l'application affiche l'aperçu, pas le produit. Ces photos étant des données externes, elles ne
garantissent ni le prix, ni la disponibilité, ni la conformité du produit.

Si la recherche d'images web échoue, l'application bascule sur des **photos libres de droits**
(Openverse, Creative Commons), affichées avec leur auteur et leur licence pour respecter
l'attribution.
