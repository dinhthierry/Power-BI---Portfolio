-- Exemples exécutables SQLite sur COS360.sqlite, dates ISO.
-- Rapprochement sans jointure de faits bruts, au niveau Site/Mois.
WITH gl AS (
 SELECT Site, Date, ROUND(SUM(Debit-Credit),2) GL
 FROM FaitComptabilite WHERE Compte='641' GROUP BY Site,Date
), paie AS (
 SELECT Site,Date,ROUND(SUM(Montant),2) Paie FROM FaitPaie GROUP BY Site,Date
), cles AS (
 SELECT Site,Date FROM gl UNION SELECT Site,Date FROM paie
)
SELECT c.Site,c.Date,g.GL,p.Paie,ROUND(g.GL-p.Paie,2) Ecart,
 CASE WHEN g.GL IS NULL OR p.Paie IS NULL THEN 'MANQUANT'
      WHEN ABS(g.GL-p.Paie)>0.01 THEN 'ECART' ELSE 'OK' END Statut
FROM cles c LEFT JOIN gl g USING(Site,Date) LEFT JOIN paie p USING(Site,Date);

-- Dénominateur pondéré : jamais de moyenne des taux par établissement.
SELECT Site, SUM(HeuresAbsence)*1.0/NULLIF(SUM(HeuresTheoriques),0) Absentéisme
FROM FaitTemps WHERE Date BETWEEN '2026-01-01' AND '2026-11-30' GROUP BY Site;

-- Dimension orpheline.
SELECT f.Id,f.Site FROM FaitComptabilite f LEFT JOIN DimSite d USING(Site) WHERE d.Site IS NULL;

-- Détection d'une charge en doublon.
SELECT Id,COUNT(*) n FROM FaitComptabilite GROUP BY Id HAVING COUNT(*)>1;

-- Les événements ne sont pas multipliés par les actions : compter séparément.
SELECT Site, COUNT(DISTINCT Evenement) AS Evenements FROM FaitEvenement GROUP BY Site;
SELECT Site, COUNT(DISTINCT Id) AS Actions FROM FaitActionQualite GROUP BY Site;

-- Simulation mapping de migration : old site external id -> unique internal key.
SELECT CentreCout AS CodeLegacy, Site AS CodeCible, Libelle FROM DimSite;

-- Contrôle de reprise sur les données du lot valide : volume et total par site.
SELECT Site,COUNT(*) NombreLignes,ROUND(SUM(Montant),2) TotalPaie
FROM FaitPaie GROUP BY Site ORDER BY Site;
