"""COS360. Données entièrement synthétiques, seed=360. Jamais de données réelles."""
from pathlib import Path
import numpy as np, pandas as pd, json, calendar, hashlib
P=Path(__file__).parent
for d in ('raw','valides','reference','rejets'): (P/d).mkdir(exist_ok=True)
R=np.random.default_rng(360)
D=pd.date_range('2024-01-01','2026-11-30')
M=pd.period_range('2024-01','2026-11',freq='M')
def df(x, cols): return pd.DataFrame(x,columns=cols)
def end(m): return m.end_time.normalize().strftime('%Y-%m-%d')
def rows_id(t, prefix): t.insert(0,'Id',[f'{prefix}{i+1:08d}' for i in range(len(t))]); return t
def save(t,name): 
    t.to_csv(P/'reference'/f'{name}.csv',index=False,encoding='utf-8',float_format='%.4f')
    return t
def money(x): return np.round(x,2)
def date(x): return pd.Timestamp(x).strftime('%Y-%m-%d')
def fr(x): return str(x)
fam=['EHPAD','SMR','Handicap hébergement','Ambulatoire','Formation','Accompagnement social']
regions=['Île-de-France','Auvergne-Rhône-Alpes','Bourgogne-Franche-Comté','Centre-Val de Loire','Grand Est','Nouvelle-Aquitaine','Occitanie','Provence-Alpes-Côte d’Azur']
sites=df([(f'SITE{i:03}',f'Structure fictive {i:03}',regions[(i-1)%8],fam[((i-1)//3)%6],f'CC{i:03}',int(R.integers(30,101)) if ((i-1)//3)%6<3 else 0) for i in range(1,92)],['Site','Libelle','Region','Famille','CentreCout','CapaciteAutorisee'])
save(sites,'DimSite')
dates=pd.DataFrame({'Date':pd.date_range('2024-01-01','2027-12-31')})
dates['Annee']=dates.Date.dt.year; dates['Mois']=dates.Date.dt.month; dates['AnneeMois']=dates.Date.dt.strftime('%Y-%m');dates['Trimestre']='T'+dates.Date.dt.quarter.astype(str);dates['Ouvre']=dates.Date.dt.dayofweek.lt(5).astype(int);dates['Date']=dates.Date.dt.strftime('%Y-%m-%d');save(dates,'DimDate')
accounts=df([('601','Achats et services','Charge'),('621','Intérim','Charge'),('641','Coût employeur','Charge'),('681','Provisions','Charge'),('606','Énergie','Charge'),('706','Produits de fonctionnement','Produit')],['Compte','Poste','Nature']);save(accounts,'DimCompte')
save(df([('BUD','Budget initial'),('REV','Budget révisé'),('2027','Scénario 2027')],['Version','Libelle']),'DimVersion')
save(df([('P1','Critique'),('P2','Majeur'),('P3','Standard')],['Priorite','Libelle']),'DimPriorite')
save(df([('FIN','Finance'),('RH','Paie / RH'),('DUI','Activité / DUI'),('QLT','Qualité'),('IT','ITSM')],['Source','Libelle']),'DimSource')
save(df([('DG','Direction générale'),('FIN','Finances'),('RH','Ressources humaines'),('OPS','Établissements'),('QLT','Qualité'),('IT','Systèmes d’information')],['Domaine','Libelle']),'DimDomaine')
# 3 200 personnes distinctes, entrées/sorties datées, deux affectations pour 6% d'entre elles.
n=3200
emp=pd.DataFrame({'Salarie':[f'SAL{i:04}' for i in range(1,n+1)],'SitePrincipal':np.tile(sites.Site,n//91+1)[:n],
 'FTE':R.choice([1,.8,.6,.5],n,p=[.76,.14,.06,.04]),'BaseBrut':money(R.lognormal(np.log(2450),.21,n)).clip(1900,5100),
 'Debut':pd.to_datetime(['2024-01-01']*n),'Fin':pd.to_datetime(['2027-12-31']*n),
 'Categorie':R.choice(['Soins','Accompagnement','Administratif','Technique','Encadrement'],n,p=[.32,.37,.14,.1,.07])})
for k,ym in enumerate(['2024-07','2025-01','2025-07','2026-01','2026-07']):
    emp.loc[n-250+k*50:n-201+k*50,'Debut']=pd.Timestamp(ym+'-01')
    emp.loc[k*50:k*50+24,'Fin']=pd.Timestamp(ym+'-01')-pd.Timedelta(days=1)
emp.loc[0,'Fin']=pd.Timestamp('2027-12-31')
a=emp[['Salarie','SitePrincipal','FTE','BaseBrut','Debut','Fin','Categorie']].rename(columns={'SitePrincipal':'Site'}).copy()
a['Part']=1.
multi=np.arange(0,n,17);a.loc[multi,'Part']=.6
b=a.loc[multi].copy();b['Part']=.4;b['Site']=[f'SITE{(int(s[-3:])+2)%91+1:03}' for s in b.Site]
a=pd.concat([a,b],ignore_index=True);a.insert(0,'Affectation',[f'AFF{i+1:05}' for i in range(len(a))]);a['ETPContractuel']=a.FTE*a.Part
save(a.assign(Debut=a.Debut.dt.strftime('%Y-%m-%d'),Fin=a.Fin.dt.strftime('%Y-%m-%d')).drop(columns=['BaseBrut']),'DimAffectation')
contr=emp[['Salarie','Debut','Fin','Categorie','FTE']].copy();contr['Debut']=contr.Debut.dt.strftime('%Y-%m-%d');contr['Fin']=contr.Fin.dt.strftime('%Y-%m-%d');save(contr,'DimSalarie')
# Génération mensuelle des heures journalières ; la même absence personne/jour est partagée entre sites.
temps=[]; snap=[]; payroll=[]
for m in M:
    d=pd.bdate_range(m.start_time,m.end_time)
    active=emp[(emp.Debut<=m.end_time)&(emp.Fin>=m.start_time)]
    base=active[['Salarie','Debut','Fin','SitePrincipal']].merge(pd.DataFrame({'dt':d}),how='cross')
    base=base[(base.dt>=base.Debut)&(base.dt<=base.Fin)]
    prob=.052+ .018*(m.month in [1,2,11,12])+.13*((base.SitePrincipal=='SITE003') & (m.year==2026) & (m.month>=3))
    base['Abs']=R.random(len(base))<prob; base['Extra']=R.random(len(base))<.055
    t=base[['Salarie','dt','Abs','Extra']].merge(a[['Salarie','Site','Affectation','ETPContractuel']],on='Salarie')
    h=7*t.ETPContractuel
    t['HeuresTheoriques']=h.round(4);t['HeuresAbsence']=np.where(t.Abs,h,0).round(4)
    t['HeuresSup']=np.where(~t.Abs & t.Extra,t.ETPContractuel*1.25,0).round(4)
    t['HeuresTravaillees']=(t.HeuresTheoriques-t.HeuresAbsence+t.HeuresSup).round(4)
    t['Motif']=np.where(t.Abs,'Absence incluse','Aucune')
    t['Date']=t.dt.dt.strftime('%Y-%m-%d')
    temps.append(t[['Affectation','Salarie','Site','Date','HeuresTheoriques','HeuresAbsence','HeuresSup','HeuresTravaillees','Motif']])
    agg=t.groupby(['Affectation','Salarie','Site'],as_index=False)[['HeuresTheoriques','HeuresAbsence','HeuresSup','HeuresTravaillees']].sum()
    ag=agg.merge(a[['Affectation','ETPContractuel','BaseBrut','Debut','Fin','Categorie']],on='Affectation')
    ag['Date']=end(m);ag['ActifFin']=(ag.Fin>=m.end_time.normalize()).astype(int)
    ag['ETPFin']=ag.ETPContractuel*ag.ActifFin;ag['ETPTravaille']=ag.HeuresTravaillees/(7*len(d))
    ag['ETPBudget']=0 # budget séparé site/mois dans FaitPlanETP
    snap.append(ag[['Affectation','Salarie','Site','Date','ActifFin','ETPFin','ETPTravaille']])
    ag['Brut']=money(ag.BaseBrut*(ag.HeuresTheoriques/(7*len(d)))*(1+.025*(m.year-2024))+ag.HeuresSup*24)
    cot=money(ag.Brut*.42)
    for code,amount in [('BRUT',ag.Brut),('COTIS',cot)]:
        pa=ag[['Affectation','Salarie','Site','Date']].copy();pa['Rubrique']=code;pa['Montant']=amount;payroll.append(pa)
temps=pd.concat(temps,ignore_index=True); temps['Id']=temps.Affectation+'_'+temps.Date;temps=temps[['Id']+[c for c in temps if c!='Id']]
save(temps,'FaitTemps')
snap=rows_id(pd.concat(snap,ignore_index=True),'SNP');save(snap,'FaitEffectif')
paie=rows_id(pd.concat(payroll,ignore_index=True),'PAY');save(paie,'FaitPaie')
# Les mouvements RH sont par personne (pas par affectation), site principal.
events=[]
for _,e in emp.iterrows():
    if e.Debut>pd.Timestamp('2024-01-01'): events.append([e.Salarie,e.SitePrincipal,date(e.Debut),'Entrée'])
    if e.Fin<pd.Timestamp('2027-01-01'): events.append([e.Salarie,e.SitePrincipal,date(e.Fin),'Sortie'])
save(rows_id(df(events,['Salarie','Site','Date','Type']),'MVT'),'FaitMouvementRH')
# Journées et activité, capacités ouvertes ; fermetures distinctes de la demande.
cap=[]; act=[]; mov=[]
for _,s in sites.iterrows():
    habitation=s.CapaciteAutorisee>0
    close=(D>=pd.Timestamp('2026-09-01'))&(D<=pd.Timestamp('2026-10-15'))&(s.Site=='SITE007')
    close|=(D>=pd.Timestamp('2026-08-01'))&(D<=pd.Timestamp('2026-10-31'))&(s.Site=='SITE003')
    opened=s.CapaciteAutorisee-np.where(close,max(2,round(s.CapaciteAutorisee*.17)) if habitation else 0,0)
    if habitation:
        p=np.clip(.91+.03*np.sin(D.dayofyear.to_numpy()/365*2*np.pi)-.06*((s.Site=='SITE003')&(D.year==2026)&(D.month>=3)),.70,.98)
        occupied=R.binomial(opened,p)
    else: occupied=np.zeros(len(D),int)
    acts=np.where(D.dayofweek<5,R.poisson(17 if s.Famille=='Ambulatoire' else 10,len(D)),0) if not habitation else np.zeros(len(D),int)
    typ='Journée' if habitation else {'Ambulatoire':'Acte','Formation':'Séance','Accompagnement social':'Accompagnement'}[s.Famille]
    for i,dt in enumerate(D):
        de=date(dt);cap.append([s.Site,de,s.CapaciteAutorisee,int(opened[i])])
        act.append([s.Site,de,typ,int(occupied[i]),int(acts[i])])
        if habitation and R.random()<.30:
            episode=f'EP{len(mov)+1:07}'
            mov.append([episode,s.Site,de,'Admission',0])
            dur=int(R.integers(10,95)); sortie=dt+pd.Timedelta(days=dur)
            if sortie<=D[-1]: mov.append([episode,s.Site,date(sortie),'Sortie',dur])
            if R.random()<.1: mov.append([episode,s.Site,date(dt),'Transfert',0])
cap=rows_id(df(cap,['Site','Date','PlacesAutorisees','PlacesOuvertes']),'CAP');act=rows_id(df(act,['Site','Date','Unite','Journees','Actes']),'ACT')
save(cap,'FaitCapacite');save(act,'FaitActivite');save(rows_id(df(mov,['Episode','Site','Date','TypeMouvement','DureeJours']),'MOU'),'FaitMouvement')
# Plan ETP : basé sur le scénario de référence 2024, gelé et évolutif. 
snap['Mois']=snap.Date.str[:7]
sitebase=snap[snap.Mois=='2024-01'].groupby('Site').ETPFin.sum().to_dict()
plan=rows_id(df([(s.Site,end(m),round(sitebase.get(s.Site,25)*(1+.028*(m.year-2024))+1.2,3)) for m in M for _,s in sites.iterrows()],['Site','Date','ETPBudget']),'ETP');save(plan,'FaitPlanETP')
# Finance : coût employeur strictement rapproché Paie; intérim dérivé des heures d'absence, charges distinctes.
sg=temps.assign(Mois=temps.Date.str[:7]).groupby(['Site','Mois']).agg(Abs=('HeuresAbsence','sum'),Theo=('HeuresTheoriques','sum')).reset_index()
pg=paie.groupby(['Site','Date'],as_index=False).Montant.sum(); pg['Mois']=pg.Date.str[:7]
ac=act.assign(Mois=act.Date.str[:7]).groupby(['Site','Mois']).agg(Journees=('Journees','sum'),Actes=('Actes','sum')).reset_index()
join=sg.merge(pg[['Site','Mois','Montant']],on=['Site','Mois'],validate='one_to_one').merge(ac,on=['Site','Mois'],validate='one_to_one')
fin=[];bud=[]; annual={}
for _,r in join.iterrows():
    m=pd.Period(r.Mois); s=sites.loc[sites.Site==r.Site].iloc[0];de=end(m)
    costs={'641':r.Montant,'621':r.Abs*(.62 if s.CapaciteAutorisee else .38)*34,'681':r.Montant*.012,
      '601':r.Montant*.19*(1+R.normal(0,.035)),'606':max(1800,r.Montant*.055)*(1+.13*(m.month in [1,2,11,12])+R.normal(0,.03)),
      '706':(r.Montant*1.32+r.Journees*23+r.Actes*12)*(.97+R.normal(0,.014))}
    for c,v in costs.items():
      v=float(money(v));fin.append([r.Site,de,c,s.CentreCout,v if c!='706' else 0,v if c=='706' else 0])
      # Budget anticipé sans utiliser absence réelle, contrôle par ETP, saisonnalité et coût moyen planifié.
      fte=sitebase[r.Site]*(1+.028*(m.year-2024))+1.2
      base=fte*2450*1.42*(1+.025*(m.year-2024))
      params={'641':base,'621':fte*151.67*.062*34*(.62 if s.CapaciteAutorisee else .38),'681':base*.012,'601':base*.19,'606':max(1800,base*.055)*(1+.13*(m.month in [1,2,11,12])),'706':base*1.32+s.CapaciteAutorisee*calendar.monthrange(m.year,m.month)[1]*.91*23+(0 if s.CapaciteAutorisee else 210*12)}
      vv=float(money(params[c]));bud.append([r.Site,de,c,'BUD',vv]);bud.append([r.Site,de,c,'REV',float(money(vv*(1.015 if c!='706' else 1.005)))])
      if m.year==2025: annual.setdefault((r.Site,c),[]).append(v)
fin=rows_id(df(fin,['Site','Date','Compte','CentreCout','Debit','Credit']),'GL'); save(fin,'FaitComptabilite')
for m in pd.period_range('2026-12','2027-12',freq='M'):
 for _,s in sites.iterrows():
  for c in accounts.Compte:
   base=float(money(np.mean(annual[s.Site,c])*(1.04 if m.year==2026 else 1.075)))
   if m.year==2026:bud.extend([[s.Site,end(m),c,'BUD',base],[s.Site,end(m),c,'REV',float(money(base*1.015))]])
   else:bud.append([s.Site,end(m),c,'2027',base])
bud=rows_id(df(bud,['Site','Date','Compte','Version','Budget']),'BUD');save(bud,'FaitBudget')
# Qualité : un événement peut avoir plusieurs actions. Date de clôture postérieure à la date d'ouverture.
ev=[]; qa=[]; campaigns=[]
for _,s in sites.iterrows():
 for m in M:
  for _ in range(R.poisson(1.7+(s.Site=='SITE003')*.9)):
   de=m.start_time+pd.Timedelta(days=int(R.integers(0,calendar.monthrange(m.year,m.month)[1])))
   if de>D[-1]:de=D[-1]
   ident=f'EV{len(ev)+1:06}';grav=R.choice(['Faible','Modérée','Grave'],p=[.65,.29,.06])
   typ=R.choice(['Événement','Réclamation'],p=[.83,.17]);ev.append([ident,s.Site,date(de),typ,grav])
   for j in range(3 if len(ev)==1 else int(R.integers(1,4))):
    due=de+pd.Timedelta(days=10 if grav=='Grave' else 30)
    done=de+pd.Timedelta(days=int(R.integers(3,60)))
    done_str=date(done) if done<=D[-1] and R.random()<.89 else ''
    qa.append([ident,s.Site,date(de),date(due),done_str,'Critique' if grav=='Grave' else 'Standard','Référent qualité'])
  required=60;valid=int(R.integers(53,61));campaigns.append([s.Site,end(m),required,valid])
save(df(ev,['Evenement','Site','Date','Type','Gravite']),'FaitEvenement')
save(rows_id(df(qa,['Evenement','Site','Date','Echeance','Cloture','Criticite','Responsable']),'QAC'),'FaitActionQualite')
save(rows_id(df(campaigns,['Site','Date','ChampsRequis','ChampsValides']),'CAM'),'FaitCampagne')
# Tickets et flux IT ; horodatage simulé, SLA rétablissement par priorité.
tickets=[]; flux=[]
for _,s in sites.iterrows():
 for m in M:
  for _ in range(R.poisson(12+(s.Site=='SITE003')*5)):
   dt=m.start_time+pd.Timedelta(days=int(R.integers(0,calendar.monthrange(m.year,m.month)[1])),hours=int(R.integers(7,18)))
   pr=R.choice(['P1','P2','P3'],p=[.04,.21,.75]);target={'P1':4,'P2':8,'P3':24}[pr]
   hours=float(round(R.lognormal(np.log(target*.62),.65),2));restore=dt+pd.Timedelta(hours=hours)
   resolved=int(restore<=D[-1]+pd.Timedelta(hours=23,minutes=59) and R.random()<.974)
   tickets.append([s.Site,date(dt),pr,R.choice(['Poste','DUI','Paie','Réseau','BI']),target,hours if resolved else np.nan,resolved,int(resolved and hours<=target),int(resolved or (D[-1]+pd.Timedelta(hours=23,minutes=59)-dt).total_seconds()/3600>=target)])
  for src in ['FIN','RH','DUI','QLT','IT']:
   failure=R.random()<.011; rec=int(R.integers(180,4000));reject=int(R.integers(1,8)) if failure else 0
   flux.append([s.Site,end(m),src,'ECHEC' if failure else 'SUCCES',rec,reject,0 if failure else 1,int(R.integers(30,120)) if failure else int(R.integers(1,23))])
save(rows_id(df(tickets,['Site','Date','Priorite','Service','SLAHeures','RetablissementH','Retabli','DansSLA','EligibleSLA']),'TKT'),'FaitTicket')
save(rows_id(df(flux,['Site','Date','Source','Statut','LignesRecues','Rejets','Valide','FraicheurH']),'LOT'),'FaitFlux')
actions=[('DG','SITE003','Arbitrer le renfort de capacité','Direction générale','2027-01-15','Ouvert','Réexaminer occupation et coûts'),('FIN','SITE003','Rapprocher paie et charges de personnel','Contrôle de gestion','2026-12-15','Ouvert','Écart justifié à 100 %'),('RH','SITE003','Analyser les absences et remplacements','DRH','2026-12-18','Ouvert','Absentéisme pondéré'),('OPS','SITE007','Analyser la fermeture et la capacité effective','Direction locale','2026-12-20','Ouvert','Places-jours ouvertes'),('QLT','SITE001','Revoir les actions critiques échues','Qualité','2026-12-12','Ouvert','Actions critiques en retard'),('IT','SITE003','Bloquer lots vides et valider rejeu','Exploitation','2026-12-08','Ouvert','Aucun lot vide publié')]
save(rows_id(df([[d,s,'2026-11-30',t,own,due,st,k] for d,s,t,own,due,st,k in actions],['Domaine','Site','Date','Action','Responsable','Echeance','Statut','Indicateur']),'PA'),'FaitPlanAction')
# Démo de disponibilité: heures suivies par site/mois, indisponibilité issue d'incidents simulés.
availability=[]
for _,r in sites.iterrows():
 for m in M:
  total=calendar.monthrange(m.year,m.month)[1]*24
  down=float(round(R.uniform(.02,8),2));availability.append([r.Site,end(m),total,down])
save(rows_id(df(availability,['Site','Date','HeuresObservees','HeuresIndisponibles']),'UP'),'FaitDisponibilite')
# Injection au niveau source. Fichier vérité de test contient les règles attendues, pas les corrections.
import shutil
for f in (P/'reference').glob('*.csv'):
 if f.stem not in ['verite_test','manifeste_sha256']: shutil.copyfile(f,P/'raw'/f.name)
truth=[]
def edit(name, func, code, detail, expected='Rejet'):
    file=P/'raw'/f'{name}.csv'; t=pd.read_csv(file,dtype={'Compte':str},keep_default_na=False,low_memory=False)
    ident=func(t);t.to_csv(file,index=False,encoding='utf-8')
    truth.append([code,name,str(ident),detail,expected])
def setrow(t,i,c,v): t.loc[i,c]=v;return t.loc[i,'Id'] if 'Id' in t else t.iloc[i,0]
def duplicate_file(name,idx,code,detail):
 f=P/'raw'/f'{name}.csv'; t=pd.read_csv(f,dtype={'Compte':str}); ident=t.iloc[idx]['Id'];pd.concat([t,t.iloc[[idx]]]).to_csv(f,index=False);truth.append([code,name,ident,detail,'Rejet'])
duplicate_file('FaitComptabilite',0,'R01','Écriture dupliquée')
def drop_budget(t):
    x=t.iloc[-100].Id;t.drop(t.index[-100],inplace=True);return x
edit('FaitBudget',drop_budget,'R02','Budget manquant','Couverture')
edit('FaitComptabilite',lambda t:setrow(t,10,'Debit',-24000),'R03','Signe négatif')
edit('FaitComptabilite',lambda t:setrow(t,11,'Site','SITE999'),'R04','Site inconnu')
edit('DimAffectation',lambda t:setrow(t,1,'Part',1.25),'R05','Part d’affectation supérieure à 100 %')
edit('DimSalarie',lambda t:setrow(t,2,'Fin','2023-12-31'),'R06','Fin avant début')
edit('FaitTemps',lambda t:setrow(t,33,'HeuresAbsence',99),'R07','Absence supérieure au théorique')
edit('FaitTemps',lambda t:setrow(t,34,'HeuresTravaillees',-2),'R08','Heures travaillées négatives')
edit('FaitPaie',lambda t:setrow(t,29,'Montant',-1000),'R09','Paie négative')
edit('FaitPaie',lambda t:setrow(t,30,'Rubrique','AUTRE'),'R10','Rubrique hors référentiel')
edit('FaitCapacite',lambda t:setrow(t,37,'PlacesOuvertes',999),'R11','Capacité ouverte excessive')
edit('FaitActivite',lambda t:setrow(t,39,'Journees',999),'R12','Journées supérieures aux places ouvertes')
edit('FaitActivite',lambda t:setrow(t,40,'Unite','Inconnue'),'R13','Unité inconnue')
duplicate_file('FaitMouvement',10,'R14','Mouvement dupliqué')
edit('FaitMouvement',lambda t:setrow(t,15,'DureeJours',-4),'R15','Durée négative')
edit('FaitActionQualite',lambda t:setrow(t,11,'Responsable',''),'R16','Responsable manquant')
edit('FaitActionQualite',lambda t:setrow(t,12,'Echeance','2020-01-01'),'R17','Échéance avant ouverture')
edit('FaitCampagne',lambda t:setrow(t,16,'ChampsValides',999),'R18','Complétude supérieure à 100 %')
edit('FaitTicket',lambda t:setrow(t,18,'SLAHeures',0),'R19','SLA nul')
edit('FaitFlux',lambda t:setrow(t,20,'LignesRecues',0),'R20','Fichier vide marqué reçu')
edit('FaitFlux',lambda t:setrow(t,21,'Source','UNKNOWN'),'R21','Source inconnue')
edit('FaitDisponibilite',lambda t:setrow(t,27,'HeuresIndisponibles',1000),'R22','Indisponibilité supérieure à l’observation')
edit('FaitComptabilite',lambda t:setrow(t,14,'Date','2023-01-01'),'R23','Date hors période')
# Cas légitimes à conserver dans le rapport
truth.extend([['L01','FaitComptabilite','Compte 681','Provision légitime distincte de la paie','Conserver'],['L02','DimAffectation','SAL0001','Double affectation 60/40 %','Conserver'],['L03','FaitCapacite','SITE003, 2026-08 à 2026-10','Fermeture de places','Conserver'],['L04','FaitActionQualite','Premier événement','Trois actions pour un dossier','Conserver'],['L05','FaitTemps','SITE003, mars-nov. 2026','Hausse réelle simulée d’absence','Conserver']])
df(truth,['Regle','Table','Identifiant','Cas','Attendu']).to_csv(P/'reference'/'verite_test.csv',index=False)
print('Génération terminée',len(temps),'lignes de temps',len(paie),'rubriques de paie',len(sites),'sites')
