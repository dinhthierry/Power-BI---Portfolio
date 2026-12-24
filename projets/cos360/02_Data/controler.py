"""Contrôles autonomes : ne lit pas verite_test pour détecter. Rejouer avec python controler.py."""
from pathlib import Path
import pandas as pd, numpy as np, json, shutil, hashlib, argparse
P=Path(__file__).parent; Q=P.parent/'06_Qualite';Q.mkdir(exist_ok=True)
def read(folder,name):
 return pd.read_csv(folder/f'{name}.csv',dtype={'Compte':str,'Version':str},keep_default_na=False,low_memory=False)
def num(x): return pd.to_numeric(x,errors='coerce')
def test(folder, label, export=False):
 data,log, rejected={},[],{}
 # Lecture à la demande : éviter la mémoire excessive
 def t(n):
  if n not in data: data[n]=read(folder,n)
  return data[n]
 def check(n,code,mask,detail,owner):
  x=t(n);mask=pd.Series(mask,index=x.index).fillna(True).astype(bool)
  bad=x.loc[mask]; k=len(bad)
  rejected.setdefault(n,set()).update(bad.index.tolist())
  impact=''
  for c in ('Montant','Debit','Budget','HeuresAbsence','Journees','LignesRecues'):
   if c in bad and k:
    impact+=f'{c} des lignes signalées={num(bad[c]).sum():.2f}; '
  log.append([label,code,n,detail,len(x),k,'ECHEC' if k else 'OK',owner,impact.strip(), 'Bloquer publication / retour source' if k else 'Aucune anomalie'])
  if export and k:
    y=bad.copy();y.insert(0,'RegleControle',code);y.to_csv(P/'rejets'/f'{n}_{code}.csv',index=False)
 s=t('DimSite');site=set(s.Site);date_min='2024-01-01';date_max='2026-11-30'
 for file in sorted(folder.glob('*.csv')):
  n=file.stem
  if n in ['verite_test','manifeste_sha256']:continue
  x=t(n)
  if 'Id' in x:
   check(n,'R01' if n=='FaitComptabilite' else 'R14' if n=='FaitMouvement' else 'UNI',x.Id.duplicated(keep='first'),'Clé unique par ligne','Propriétaire source')
  if 'Site' in x:
   check(n,'R04' if n=='FaitComptabilite' else 'REF-SITE',~x.Site.isin(site),'Identifiant site dans le référentiel','Référent référentiel')
  if 'Date' in x and not n.startswith('Dim'):
   check(n,'R23' if n=='FaitComptabilite' else 'DATE',~x.Date.between(date_min,'2027-12-31' if n=='FaitBudget' else date_max),'Date métier dans le périmètre','Propriétaire source')
 # Finances
 x=t('FaitComptabilite')
 check('FaitComptabilite','R03',(num(x.Debit)<0)|(num(x.Credit)<0)|((num(x.Debit)>0)&(num(x.Credit)>0)),'Signe conforme débit/crédit unilatéral','DAF')
 check('FaitComptabilite','REF-COMPTE',~x.Compte.isin(t('DimCompte').Compte),'Compte référencé','DAF')
 b=t('FaitBudget'); expected={(s,dt,c,v) for s in site for dt in pd.date_range('2024-01-31','2027-12-31',freq='ME').strftime('%Y-%m-%d') for c in t('DimCompte').Compte for v in (['2027'] if dt.startswith('2027') else ['BUD','REV'])}
 present=set(zip(b.Site,b.Date,b.Compte,b.Version));missing=expected-present
 log.append([label,'R02','FaitBudget','Couverture budget site/mois/compte/version',len(expected),len(missing),'ECHEC' if missing else 'OK','Contrôle de gestion','Montant inconnu (ne pas remplacer par zéro)','Demander budget source' if missing else 'Couverture complète'])
 if export and missing:pd.DataFrame(sorted(missing),columns=['Site','Date','Compte','Version']).to_csv(P/'rejets'/'budget_manquant.csv',index=False)
 # RH, temps
 a=t('DimAffectation'); share=a.groupby('Salarie').Part.transform('sum')
 check('DimAffectation','R05',(num(a.Part)<=0)|(num(a.Part)>1)|(abs(share-1)>.0001),'Somme des parts des affectations = 100 %','DRH')
 d=t('DimSalarie')
 check('DimSalarie','R06',d.Fin<d.Debut,'Contrat début ≤ fin','DRH')
 x=t('FaitTemps')
 check('FaitTemps','R07',(num(x.HeuresAbsence)<0)|(num(x.HeuresAbsence)>num(x.HeuresTheoriques)),'Heures absentes entre 0 et théoriques','Gestion des temps')
 check('FaitTemps','R08',(num(x.HeuresTravaillees)<0)|(abs(num(x.HeuresTravaillees)-(num(x.HeuresTheoriques)-num(x.HeuresAbsence)+num(x.HeuresSup)))>.001),'Travail = théoriques – absences + heures sup, non négatif','Gestion des temps')
 x=t('FaitPaie');check('FaitPaie','R09',num(x.Montant)<0,'Rubrique de paie non négative dans cette convention','Paie')
 check('FaitPaie','R10',~x.Rubrique.isin(['BRUT','COTIS']),'Rubrique BRUT/COTIS autorisée','Paie')
 # Capacité / activité
 x=t('FaitCapacite');check('FaitCapacite','R11',(num(x.PlacesOuvertes)>num(x.PlacesAutorisees))|(num(x.PlacesOuvertes)<0),'Capacité ouverte <= autorisée','Établissement')
 a=t('FaitActivite');j=a.merge(x[['Site','Date','PlacesOuvertes']],on=['Site','Date'],how='left',validate='one_to_one')
 check('FaitActivite','R12',(num(j.Journees)>num(j.PlacesOuvertes))|(num(j.Journees)<0)|j.PlacesOuvertes.isna(),'Journées ≤ places ouvertes','Établissement')
 check('FaitActivite','R13',~a.Unite.isin(['Journée','Acte','Séance','Accompagnement']),'Unité d’activité connue','Établissement')
 x=t('FaitMouvement');check('FaitMouvement','R15',num(x.DureeJours)<0,'Durée non négative','Admissions')
 # Qualité
 x=t('FaitActionQualite');check('FaitActionQualite','R16',x.Responsable.str.strip().eq(''),'Responsable renseigné','Qualité')
 check('FaitActionQualite','R17',(x.Echeance<x.Date)|((x.Cloture!='')&(x.Cloture<x.Date)),'Chronologie ouverture, échéance, clôture','Qualité')
 x=t('FaitCampagne');check('FaitCampagne','R18',(num(x.ChampsValides)>num(x.ChampsRequis))|(num(x.ChampsValides)<0),'Champs valides ≤ requis','Qualité')
 x=t('FaitTicket');check('FaitTicket','R19',num(x.SLAHeures)<=0,'SLA strictement positif','DSI')
 x=t('FaitFlux');check('FaitFlux','R20',(x.Statut=='SUCCES')&(num(x.LignesRecues)<=0),'Aucun lot vide marqué succès','Exploitation')
 check('FaitFlux','R21',~x.Source.isin(t('DimSource').Source),'Source dans le référentiel','Exploitation')
 x=t('FaitDisponibilite');check('FaitDisponibilite','R22',(num(x.HeuresIndisponibles)>num(x.HeuresObservees))|(num(x.HeuresIndisponibles)<0),'Indisponibilité ≤ observation','DSI')
 # Rapprochement indépendant comptabilité / paie, au centime.
 gl=t('FaitComptabilite').query('Compte=="641"').groupby(['Site','Date']).Debit.sum()
 pa=t('FaitPaie').groupby(['Site','Date']).Montant.sum()
 diff=gl.sub(pa,fill_value=0);n=int((diff.abs()>.0101).sum())
 log.append([label,'CTRL-PAIE','Finance ↔ Paie','Rapprochement compte 641 / coût employeur',len(diff),n,'ECHEC' if n else 'OK','DAF / DRH',f'Net GL - paie={diff.sum():.2f} € ; absolu={diff.abs().sum():.2f} €','Rapprocher avec la source'])
 if export: diff[diff.abs()>.0101].rename('Ecart').to_csv(P/'rejets'/'rapprochement_paie.csv')
 # Identifiants d'affectation et d'événements dans chaque table ; clés de dimensions uniques.
 for name,key,ref,rkey in [('FaitTemps','Affectation','DimAffectation','Affectation'),('FaitPaie','Salarie','DimSalarie','Salarie'),('FaitActionQualite','Evenement','FaitEvenement','Evenement')]:
  xx=t(name);check(name,'REF-'+key,~xx[key].isin(t(ref)[rkey]),'Clé étrangère valide','Propriétaire source')
 logs=pd.DataFrame(log,columns=['Lot','Regle','Table','Controle','LignesControlees','LignesEnErreur','Resultat','Responsable','ImpactBrut','Action'])
 if export:
  summary=[]
  for name,x in data.items(): summary.append([name,len(x),len(rejected.get(name,set()))])
  pd.DataFrame(summary,columns=['Table','LignesRecues','LignesDistinctesRejetees']).to_csv(Q/'volumes_raw.csv',index=False)
 return logs
if __name__=='__main__':
 raw=test(P/'raw','L01-brut',True)
 valid=test(P/'reference','L02-rejeu_source',False)
 report=pd.concat([raw,valid],ignore_index=True);report.to_csv(Q/'journal_controles.csv',index=False)
 truth=pd.read_csv(P/'reference'/'verite_test.csv');expected=set(truth[truth.Attendu!='Conserver'].Regle)
 triggered=set(raw[raw.Resultat=='ECHEC'].Regle);print('Règles injectées détectées:',len(expected&triggered),'/',len(expected))
 truth['Detection']=truth.apply(lambda r: ('PASS' if r.Regle in triggered else 'FAIL') if r.Attendu!='Conserver' else 'À vérifier au cas métier',axis=1)
 truth.to_csv(Q/'registre_anomalies.csv',index=False)
 if (valid.Resultat!='OK').any(): raise SystemExit('Rejeu source non valide: '+str(valid[valid.Resultat!='OK'][['Regle','Table','LignesEnErreur']].to_dict('records')))
 for f in (P/'reference').glob('*.csv'):
  if f.stem not in ['verite_test','manifeste_sha256']:shutil.copyfile(f,P/'valides'/f.name)
 # Une seule publication complète, pas d'écrasement par le premier lot.
 pd.DataFrame([['L00','Référence saine','VALIDE'],['L01','RAW avec anomalies','REJETE'],['L02','Rejeu source indépendant simulé','PUBLIE']],columns=['Lot','Origine','Decision']).to_csv(Q/'historique_lots.csv',index=False)
 print('Contrôles bloquants RAW',len(raw[raw.Resultat=='ECHEC']),'contrôles passés L02',len(valid))
