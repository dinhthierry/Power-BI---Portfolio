"""Construit un entrepôt SQLite local à partir des CSV valides; aucune connexion externe."""
from pathlib import Path
import sqlite3,pandas as pd,argparse
p=Path(__file__).parent
ap=argparse.ArgumentParser();ap.add_argument('--db',default=str(p/'COS360.sqlite'));a=ap.parse_args()
db=sqlite3.connect(a.db);db.executescript('PRAGMA journal_mode=OFF; PRAGMA synchronous=OFF;')
# Une reconstruction est explicite et idempotente; ne pas relancer dans une base de production.
db.executescript((p/'schema.sql').read_text())
for f in sorted((p/'valides').glob('*.csv')):
 db.execute('DELETE FROM "'+f.stem+'"');db.commit()
 for c in pd.read_csv(f,dtype={'Compte':str,'Version':str},chunksize=100000):
  c.to_sql(f.stem,db,if_exists='append',index=False)
db.execute('CREATE INDEX IF NOT EXISTS idx_temps_site_date ON FaitTemps(Site,Date)')
db.execute('CREATE INDEX IF NOT EXISTS idx_gl_site_date ON FaitComptabilite(Site,Date,Compte)')
db.execute('CREATE INDEX IF NOT EXISTS idx_paie_site_date ON FaitPaie(Site,Date)')
db.commit()
period="Date BETWEEN '2026-01-01' AND '2026-11-30'"
results=[]
def chk(name,q,expected,tol=.01):
 got=db.execute(q).fetchone()[0];ok=abs(got-expected)<=tol if isinstance(expected,(int,float)) else got==expected
 results.append([name,expected,got,'PASS' if ok else 'FAIL',q])
s=pd.read_json(p.parent/'05_Analyses'/'synthese.json',typ='series')['stats']
chk('SQL01 — population synthétique','SELECT COUNT(DISTINCT Salarie) FROM DimSalarie',3200)
chk('SQL02 — temps, clé unique','SELECT COUNT(*)-COUNT(DISTINCT Id) FROM FaitTemps',0)
chk('SQL03 — charge nette',"SELECT SUM(Debit-Credit) FROM FaitComptabilite WHERE "+period+" AND Compte<>'706'",s['Charges'])
chk('SQL04 — paie',"SELECT SUM(Montant) FROM FaitPaie WHERE "+period,s['Paie'])
chk('SQL05 — absence pondérée',"SELECT SUM(HeuresAbsence)*1.0/SUM(HeuresTheoriques) FROM FaitTemps WHERE "+period,s['Absentéisme'],1e-8)
chk('SQL06 — capacité ouverte',"SELECT SUM(PlacesOuvertes) FROM FaitCapacite WHERE "+period,s['PlacesJour'])
chk('SQL07 — occupation','SELECT (SELECT SUM(Journees) FROM FaitActivite WHERE '+period+')*1.0/(SELECT SUM(PlacesOuvertes) FROM FaitCapacite WHERE '+period+')',s['Occupation'],1e-8)
chk('SQL08 — effectif distinct',"SELECT COUNT(DISTINCT Salarie) FROM FaitEffectif WHERE Date='2026-11-30' AND ActifFin=1",s['Effectif'])
chk('SQL09 — SLA pondéré',"SELECT SUM(DansSLA)*1.0/SUM(EligibleSLA) FROM FaitTicket WHERE "+period,s['SLA'],1e-8)
chk('SQL10 — périmètre SITE003',"SELECT COUNT(DISTINCT Site) FROM FaitPaie WHERE Site='SITE003'",1)
pd.DataFrame(results,columns=['Test','Attendu','Obtenu','Statut','SQL']).to_csv(p.parent/'06_Qualite'/'recette_sql.csv',index=False)
db.close();print('SQL',sum(x[3]=='PASS' for x in results),'/',len(results))
