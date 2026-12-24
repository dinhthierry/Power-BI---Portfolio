# COS 360 — Fondation COS, démonstration indépendante

**Maquette de pilotage sur données intégralement synthétiques** ; non affiliée, non validée et non commandée par la Fondation COS. Les chiffres ci-dessous décrivent exclusivement la simulation, jamais l'organisation réelle. Démonstration développée avec assistance IA.

[Ouvrir la démonstration interactive](https://dinhthierry.github.io/Power-BI---Portfolio/demos/cos360.html) (après activation Pages).

## Objectif
Construire un pilotage commun à six directions : DG, finances, RH, établissements, qualité et DSI. Période janvier 2024 à novembre 2026 ; scénario de budget 2027 sans réalisé. 91 structures, 3 200 personnes fictives et 3 185 couples site-mois.

## Architecture et contrôle
- Données générées via Python (seed 360), contrôle de cohérence et rejet des lignes non conformes.
- Schéma en étoile : 28 tables dont support mesures, 47 relations, 67 mesures DAX générées, 16 pages PBIR.
- Dictionnaire de données, Power Query M, SQL et gouvernance.
- 23 anomalies injectées et identifiées ; simulation de rejeu L02.

## Analyse et recommandations (simulation)
Janvier–novembre 2026 : 153,93 M€ de charges, 3 076 actifs distincts en fin de période, 90,9 % d'occupation et 59 actions critiques en retard. Le site fictif SITE003 dépasse le budget de 184,6 k€ ; absentéisme 16,4 %. Examiner remplacements, intérim et capacité ouverte, sans établir de causalité à partir d'une corrélation.

## Documentation versionnée
- [Génération](02_Data/generer.py) · [contrôles](02_Data/controler.py) · [SQL](02_Data/schema.sql)
- [Mesures DAX](03_Modele/Mesures_DAX.txt) · [Power Query M](03_Modele/Requetes_PowerQuery.m) · [catalogue KPI](03_Modele/Catalogue_KPI.csv)
- [Champs](03_Modele/Champs.csv) · [tables](03_Modele/Tables.csv) · [relations](03_Modele/Relations.csv) · [thème](03_Modele/Theme_COS360.json)
- [Analyse métier](05_Analyses/Notes_d_analyse.md) · [gouvernance et migration](07_Exploitation/Gouvernance_Reprise_Migration.md)

## Validation
Le projet original a fait l'objet de contrôles Python/SQL, validation statique PBIR et tests de l'aperçu HTML. Le moteur Power BI Desktop et RLS natifs n'ont pas été exécutés ici. Ce dépôt contient le projet PBIP/PBIR, le modèle TMSL, les instructions de génération, et une sélection de documentation. Les CSV volumineux et les résultats de détail ne sont pas publiés.

## Reproduire le projet natif
Depuis ce dossier, installer les dépendances (Python 3.11+), exécuter `python 02_Data/generer.py`, puis `python 02_Data/controler.py` et `python 03_Modele/construire_modele.py`. Ouvrir `04_PowerBI/COS360.pbip` dans Power BI Desktop récent sous Windows, définir le paramètre DataRoot sur le dossier absolu `02_Data/valides`, actualiser et vérifier les mesures et la sécurité. L’exécution de ce parcours natif reste à réaliser. Quelques centaines de Mo sont nécessaires pour les CSV générés. Les rapports PDF et autres livrables d'origine ne font pas partie de cette publication.
