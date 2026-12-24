# COS360 — Analyses calculées (données fictives)

## Direction générale — Un groupe sous budget, un site sous tension

**Constat.** Les charges atteignent 153,93 M€ pour 156,08 M€ prévues, soit -1,4 % d’écart. Elles augmentent pourtant de +4,0 % sur un an. SITE003 affiche le plus grand dépassement positif (184,6 k€).

**Analyse.** Le profil groupe masque une divergence locale : SITE003 combine 16,4 % d’absentéisme et 86,4 % d’occupation contre 91,2 % en N−1. La fermeture de places modifie le dénominateur. Le reporting ne permet pas de confirmer une causalité clinique.

**Actions.**
- DG / DAF | Arbitrer SITE003 sans réduire la qualité | 15/01/2027 | Écart suivi par poste
- DRH / OPS | Vérifier moyens, absence, fermeture | 15/12/2026 | ETP et capacité valides
- DSI | Maintenir la couverture des données | 08/12/2026 | Flux valides ≥ 99 %

**Limites.** Comparaison janvier–novembre 2026 vs janvier–novembre 2025, périmètre synthétique constant. Le budget n’est pas une norme de qualité ni une preuve d’économie.

## Direction financière — Expliquer l’écart, pas seulement le constater

**Constat.** Tous postes agrégés : l’écart de -2,15 M€ est expliqué par -1 223,1 k€ de personnel et -585,7 k€ d’intérim, plus les autres comptes. SITE003 dépasse à lui seul son budget de 184,6 k€.

**Analyse.** Sur SITE003, charges +220,6 k€ N−1 ; intérim +114,6 k€, soit 52,0 % de la hausse nette arithmétique. Le compte 641 se rapproche exactement avec la paie groupe ; les provisions de 1,42 M€ restent hors périmètre comparable.

**Actions.**
- Contrôle de gestion | Décomposer écart SITE003 par compte | 15/12/2026 | 100 % écart réconcilié
- DAF / RH | Distinguer provisions, intérim et paie | 18/12/2026 | Écart 641/paie ≤ 0,01 €
- DAF | Revoir budget remplacements 2027 | 15/01/2027 | Hypothèses signées

**Limites.** Les montants sont simulés et les conventions comptables simplifiées. Projection mécanique annuelle à valider avec les engagements et saisonnalités.

## Ressources humaines — Isoler les absences et la tension ETP

**Constat.** À fin novembre, 3 076 salariés distincts pour 2 838,2 ETP contractuels. Les ETP travaillés moyens sont 2 688,8 contre 2 981,4 budgétés. Sur SITE003, l’absentéisme passe de 6,2 % à 16,4 %.

**Analyse.** Les heures d’absence de SITE003 augmentent de 5 436 h. L’intérim croît de 114,6 k€, selon le mécanisme de remplacement simulé. Le poste RH doit vérifier les plannings, quotités et motifs inclus avant de conclure sur un site réel.

**Actions.**
- DRH | Étudier absences et couverture postes | 18/12/2026 | Taux pondéré à suivre
- Paie | Valider affectations 60/40 et clés | 12/12/2026 | Pas de double compte
- Managers locaux | Tester alternatives de remplacement | 15/01/2027 | Heures non couvertes

**Limites.** Un salarié affecté à deux sites compte une seule fois au groupe. Temps théorique simplifié (jours ouvrés × 7 h), sans conventions locales ni données médicales.

## Établissements — Ne pas confondre capacité et activité

**Constat.** Sur SITE007, 405 places-jours autorisées sont indisponibles. L’occupation sur places ouvertes est de 91,2 %, contre 89,1 % sur autorisées. Ce changement de base explique une partie de la différence.

**Analyse.** Au groupe, les journées reculent de 3 818 sur N−1, tandis que 1 785 places-jours sont fermées. Ces deux éléments ne prouvent pas que la fermeture explique toute la baisse : demande et organisation doivent être vérifiées.

**Actions.**
- Direction SITE007 | Qualifier fermeture locale | 20/12/2026 | Places-jours justifiées
- Admissions | Dédupliquer transferts et épisodes | 14/12/2026 | Entrées distinctes
- Direction activité | Comparer par famille de service | 20/01/2027 | Unités homogènes

**Limites.** Les mouvements d’admission et sortie sont une population de démonstration ; ils ne constituent pas une reconstitution individuelle complète du stock de présence.

## Direction qualité — Traiter les actions arrivées à échéance

**Constat.** Le stock critique non clos et échu à fin novembre s’établit à 59 actions, contre 40 en N−1. La clôture à temps des actions dues est de 40,5 %. Les campagnes atteignent 94,1 % de complétude pondérée.

**Analyse.** Le stock en retard peut traduire des actions réellement non traitées ou un retard de mise à jour. Séparer événements et actions évite les doubles comptes. Le circuit urgent doit fonctionner indépendamment de la BI.

**Actions.**
- Qualité | Revue de toutes les actions critiques | 12/12/2026 | Stock critique vers 0
- Référents locaux | Compléter champs applicables | 20/12/2026 | Complétude ≥ 98 %
- DSI / Qualité | Contrôler délai de saisie | 15/01/2027 | Écarts de statut justifiés

**Limites.** Cibles pédagogiques, pas de seuil réglementaire ANAP/HAS. Les dossiers synthétiques ne sont ni des signalements de patients ni des données cliniques.

## Direction SI & data — Fiabiliser les services et le dernier lot

**Constat.** Le taux de rétablissement sous SLA est de 74,9 %, contre 75,6 % en N−1. Délai médian 12,0 h. Les lots valides représentent 4 958/5 005 ; couverture dernier mois 98,9 %.

**Analyse.** Le lot brut de qualité a déclenché 24 contrôles en échec (23 anomalies injectées et contrôles dérivés). Toutes les 23 injections sont détectées ; le rejeu source a passé les 76 contrôles. Un fichier vide est bloqué et le lot sain reste publié.

**Actions.**
- Exploitation | Bloquer lots vides et tester rejeu | 08/12/2026 | 0 publication vide
- Responsable support | Analyser SLA par priorité | 16/12/2026 | SLA simulé ≥ 90 %
- DSI / métiers | Signer les contrôles de migration | 15/01/2027 | Totaux rapprochés

**Limites.** SLA = rétablissement, pas clôture. Les tickets ouverts non échus sont exclus ; les ouverts échus sont inclus en échec à fin novembre. Disponibilité simulée séparément.