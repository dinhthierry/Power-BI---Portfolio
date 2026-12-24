from pathlib import Path
import pandas as pd, json, uuid, re, collections
from mesures import M
ROOT=Path(__file__).resolve().parents[1]; DATA=ROOT/'02_Data'/'valides'; OUT=ROOT/'04_PowerBI'; MOD=OUT/'COS360.SemanticModel'; REP=OUT/'COS360.Report'
MOD.mkdir(exist_ok=True)
def write(p,x):
 p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(x,ensure_ascii=False,indent=2),encoding='utf-8')
def guid(x):return str(uuid.uuid5(uuid.NAMESPACE_URL,'COS360:'+x))
def hexid(x):return uuid.uuid5(uuid.NAMESPACE_URL,'COS360:'+x).hex[:20]
def sc(p):return 'https://developer.microsoft.com/json-schemas/fabric/'+p+'/schema.json'
# fix KPI availability division: blank if no observation, avoiding spurious 100%.
M['Disponibilité']['expression']='VAR total=SUM(FaitDisponibilite[HeuresObservees]) RETURN IF(total>0,1-DIVIDE(SUM(FaitDisponibilite[HeuresIndisponibles]),total))'
# Default actual-based KPIs: budget for same selected months, excluding future actual periods (budget page shows scenario separately).
M['Budget charges']['expression']='CALCULATE(SUM(FaitBudget[Budget]),DimCompte[Nature]="Charge",DimVersion[Version]="BUD",KEEPFILTERS(DimDate[Date]<=DATE(2026,11,30)))'
M['Budget révisé charges']['expression']='CALCULATE(SUM(FaitBudget[Budget]),DimCompte[Nature]="Charge",DimVersion[Version]="REV",KEEPFILTERS(DimDate[Date]<=DATE(2026,11,30)))'
# Use explicit table of measure definitions.
kpis=pd.DataFrame([{'KPI':n,**k} for n,k in M.items()]);kpis[['KPI','groupe','definition','limites','responsable']].to_csv(DATA/'DimKPI.csv',index=False)
keys={'DimDate':'Date','DimSite':'Site','DimCompte':'Compte','DimVersion':'Version','DimPriorite':'Priorite','DimSource':'Source','DimDomaine':'Domaine','DimAffectation':'Affectation','DimSalarie':'Salarie','DimKPI':'KPI'}
datecols={'Date','Debut','Fin','Echeance','Cloture'}
intcols={'Annee','Mois','Ouvre','CapaciteAutorisee','PlacesAutorisees','PlacesOuvertes','Journees','Actes','DureeJours','ActifFin','ChampsRequis','ChampsValides','SLAHeures','Retabli','DansSLA','EligibleSLA','LignesRecues','Rejets','Valide','FraicheurH','HeuresObservees'}
floatcols={'FTE','Part','ETPContractuel','ETPFin','ETPTravaille','ETPBudget','Montant','Debit','Credit','Budget','HeuresTheoriques','HeuresAbsence','HeuresSup','HeuresTravaillees','RetablissementH','HeuresIndisponibles'}
descs={
 'Id':'Identifiant technique unique de la ligne','Site':'Identifiant de structure fictive','Date':'Date métier (ISO), fin de mois pour les faits mensuels','Salarie':'Identifiant synthétique d’une personne','Affectation':'Identifiant technique de rattachement site/personne','Part':'Fraction affectée à la structure','FTE':'Quotité de travail contractuelle','ETPContractuel':'Quotité × part affectée','ETPFin':'ETP actif à la fin de la période','ETPTravaille':'Heures travaillées / référence temps plein du mois','ActifFin':'1 si contrat actif en fin de mois','Montant':'Montant de rubrique, euros','Debit':'Montant débit, euros','Credit':'Montant crédit, euros','Budget':'Enveloppe budgétaire phasée, euros','PlacesAutorisees':'Capacité autorisée quotidienne','PlacesOuvertes':'Capacité réellement ouverte quotidienne','Journees':'Journées d’hébergement réalisées','Actes':'Volume de la prestation indiquée par Unite','Episode':'Identifiant synthétique du séjour','DureeJours':'Durée de séjour à la sortie','Evenement':'Identifiant du dossier événement','RetablissementH':'Durée de rétablissement du ticket en heures, null si ouvert','EligibleSLA':'Dénominateur SLA (rétabli ou déjà échu à arrêté fixe)','DansSLA':'1 si ticket rétabli dans le SLA','FraicheurH':'Âge de la source en heures','Valide':'1 si lot valide','Cloture':'Date de clôture ; vide si non clôturé','Responsable':'Fonction responsable, jamais identité réelle'}
gran={'DimSite':'structure','DimDate':'jour','DimCompte':'compte','DimVersion':'version budgétaire','DimPriorite':'priorité','DimSource':'source','DimDomaine':'direction','DimAffectation':'affectation datée','DimSalarie':'personne fictive','DimKPI':'mesure','FaitTemps':'affectation × jour ouvré','FaitComptabilite':'écriture site/mois/compte','FaitBudget':'site × mois × compte × version','FaitPaie':'affectation × mois × rubrique','FaitEffectif':'affectation × mois','FaitPlanETP':'site × mois','FaitMouvementRH':'mouvement individuel principal','FaitCapacite':'site × jour','FaitActivite':'site × jour × unité','FaitMouvement':'mouvement de séjour','FaitEvenement':'dossier','FaitActionQualite':'action qualité','FaitCampagne':'site × mois','FaitTicket':'ticket','FaitFlux':'site × mois × source','FaitPlanAction':'action de pilotage','FaitDisponibilite':'site × mois'}
tables=[];cols=[]; info=[]; rels=[]; sql=[]; queries=[]; known={}
for f in sorted(DATA.glob('*.csv')):
 n=f.stem; h=pd.read_csv(f,nrows=8,keep_default_na=False,dtype=str); columns=[];mtypes=[];sqlcols=[]
 for c in h.columns:
  ty,mt,st=('dateTime','type date','TEXT') if c in datecols else ('int64','Int64.Type','INTEGER') if c in intcols else ('double','type number','REAL') if c in floatcols else ('string','type text','TEXT')
  co={'name':c,'dataType':ty,'sourceColumn':c,'summarizeBy':'none','lineageTag':guid(n+'.'+c)}
  if c==keys.get(n): co['isKey']=True
  if ty=='dateTime':co['formatString']='yyyy-MM-dd'
  if c in ('Id','Affectation','Salarie') and n.startswith('Fait'):co['isHidden']=True
  if ty=='double':co['formatString']='#,0.00'
  columns.append(co);mtypes.append('{"'+c+'", '+mt+'}')
  sqlcols.append('"'+c+'" '+st+(' PRIMARY KEY' if c==keys.get(n) or c=='Id' else ''))
  description=descs.get(c,{'Libelle':'Libellé de référence','Nature':'Charge ou produit','Famille':'Famille d’activité','Region':'Région synthétique d’intervention','Source':'Code de la source','Gravite':'Gravité du dossier','Version':'Version du budget','Type':'Catégorie métier','Unite':'Unité de mesure métier','ETPBudget':'ETP prévus','HeuresTheoriques':'Heures prévues','HeuresTravaillees':'Heures travaillées','HeuresAbsence':'Heures absentes incluses','HeuresSup':'Heures supplémentaires','ChampsRequis':'Champs applicables requis','ChampsValides':'Champs requis valides','SLAHeures':'Objectif de rétablissement en heures'}.get(c,c.replace('_',' ')+' — attribut métier simulé'))
  cols.append([n,c,ty,description,'€' if c in ['Montant','Debit','Credit','Budget'] else 'h' if 'Heures' in c or c.endswith('H') else 'jour' if c in datecols else '', 'CSV synthétique', 'PK' if c==keys.get(n) or c=='Id' else 'FK' if c in ['Site','Salarie','Affectation','Compte','Date','Source','Version','Domaine','Priorite'] else '', 'Non' if c in ['Cloture','RetablissementH'] else 'Oui',str(h[c].iloc[0]) if len(h) else '', 'Interne fictif RH' if n in ['DimSalarie','DimAffectation','FaitPaie','FaitTemps','FaitEffectif'] else 'Fictif interne','Import typé en-US',n[4:] if n.startswith('Fait') else 'Référentiel'])
 count=sum(1 for _ in f.open(encoding='utf-8'))-1
 info.append([n,gran.get(n,'référence'),count,f.name, 'Dimension' if n.startswith('Dim') else 'Fait','CSV synthétique / L02'])
 sql.append('CREATE TABLE IF NOT EXISTS "'+n+'" ('+', '.join(sqlcols)+');')
 expr=['let','  Source = Csv.Document(File.Contents(DataRoot & "\\" & "'+f.name+'"), [Delimiter=",", Encoding=65001, QuoteStyle=QuoteStyle.Csv]),','  Headers = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),','  Nullables = Table.ReplaceValue(Headers,"",null,Replacer.ReplaceValue,Table.ColumnNames(Headers)),','  Typed = Table.TransformColumnTypes(Nullables, {'+', '.join(mtypes)+'}, "en-US")','in','  Typed']
 table={'name':n,'lineageTag':guid(n),'columns':columns,'partitions':[{'name':n,'mode':'import','source':{'type':'m','expression':expr}}],'annotations':[{'name':'PBI_ResultType','value':'Table'}]}
 if n=='DimDate':table['dataCategory']='Time'
 if n in ['DimSalarie','DimAffectation']:table['isHidden']=True
 tables.append(table);known[n]=set(h.columns)
 queries.append('// '+n+'\n'+'\n'.join(expr))
# Mesures centrales
tables.append({'name':'Mesures','lineageTag':guid('Mesures'),'columns':[{'name':'Support','sourceColumn':'Support','dataType':'string','isHidden':True,'summarizeBy':'none'}],'partitions':[{'name':'Mesures','mode':'import','source':{'type':'m','expression':'#table(type table [Support = text], {{"KPI"}})'}}],'measures':[{'name':n,'expression':k['expression'],'formatString':k['format'],'description':k['definition']+' '+k['limites'],'displayFolder':k['groupe'],'lineageTag':guid('M.'+n)} for n,k in M.items()]})
linkkeys={'Site':'DimSite','Date':'DimDate','Compte':'DimCompte','Version':'DimVersion','Priorite':'DimPriorite','Source':'DimSource','Domaine':'DimDomaine','Affectation':'DimAffectation','Salarie':'DimSalarie'}
for n,cs in known.items():
 if not n.startswith('Fait'):continue
 for c,d in linkkeys.items():
  if c in cs and d in known:
   rels.append({'name':guid(n+c),'fromTable':n,'fromColumn':c,'toTable':d,'toColumn':c,'crossFilteringBehavior':'oneDirection','isActive':True})
model={'name':'COS360','compatibilityLevel':1600,'model':{'culture':'fr-FR','sourceQueryCulture':'fr-FR','defaultPowerBIDataSourceVersion':'powerBI_V3','dataAccessOptions':{'legacyRedirects':True,'returnErrorValuesAsNull':True},'tables':tables,'relationships':rels,'expressions':[{'name':'DataRoot','kind':'m','expression':'"C:\\COS360\\02_Data\\valides" meta [IsParameterQuery=true, Type="Text", IsParameterQueryRequired=true]','description':'Chemin local des CSV valides, à renseigner dans Power Query.'}],'roles':[{'name':'Direction_SITE003','modelPermission':'read','tablePermissions':[{'name':'DimSite','filterExpression':'[Site]="SITE003"'},{'name':'DimAffectation','filterExpression':'[Site]="SITE003"'},{'name':'DimSalarie','filterExpression':'[Salarie] IN SELECTCOLUMNS(FILTER(DimAffectation,DimAffectation[Site]="SITE003"),"ID",DimAffectation[Salarie])'}]}],'annotations':[{'name':'PBI_QueryOrder','value':json.dumps(['DataRoot']+[t['name'] for t in tables],ensure_ascii=False)},{'name':'PBI_ProTooling','value':'["DevMode"]'},{'name':'__PBI_TimeIntelligenceEnabled','value':'0'}]}}
write(MOD/'model.bim',model);write(MOD/'definition.pbism',{'$schema':sc('item/semanticModel/definitionProperties/1.0.0'),'version':'1.0','settings':{}})
write(MOD/'.platform',{'$schema':sc('gitIntegration/platformProperties/2.0.0'),'metadata':{'type':'SemanticModel','displayName':'COS360'},'config':{'version':'2.0','logicalId':guid('ModelItem')}})
(ROOT/'03_Modele'/'Mesures_DAX.txt').write_text('\n\n'.join(f'// {k["groupe"]} | {k["definition"]}\n{n} = {k["expression"]}' for n,k in M.items()),encoding='utf-8')
(ROOT/'03_Modele'/'Requetes_PowerQuery.m').write_text('// Paramètre DataRoot (modifier avant actualisation)\n"C:\\COS360\\02_Data\\valides" meta [IsParameterQuery=true, Type="Text", IsParameterQueryRequired=true]\n\n'+'\n\n'.join(queries),encoding='utf-8')
(ROOT/'02_Data'/'schema.sql').write_text('-- SQLite compatible ; jeu fictif\n'+'\n'.join(sql),encoding='utf-8')
pd.DataFrame(cols,columns=['Table','Champ','Type','Definition','Unite','Source','Cle','Obligatoire','Exemple','Sensibilite','Transformation','Proprietaire']).to_csv(ROOT/'03_Modele'/'Champs.csv',index=False)
pd.DataFrame(info,columns=['Table','Granularite','Lignes','Fichier','Type','Provenance']).to_csv(ROOT/'03_Modele'/'Tables.csv',index=False)
pd.DataFrame(rels).assign(Cardinalite='N:1',Filtre='Dimension → fait').to_csv(ROOT/'03_Modele'/'Relations.csv',index=False)
kpis.to_csv(ROOT/'03_Modele'/'Catalogue_KPI.csv',index=False)
# Theme inspired by public visual identity, not official chart. Source cited in docs.
theme={'name':'COS360 Démonstration','dataColors':['#075985','#009EAF','#8CB832','#C63C4B','#5072A7','#D18837','#64748B','#9260A7'],'background':'#F3F7FA','foreground':'#15334B','tableAccent':'#009EAF','good':'#24724A','neutral':'#BB7A20','bad':'#B63143','textClasses':{'title':{'fontFace':'Segoe UI Semibold','fontSize':13,'color':'#15334B'},'label':{'fontFace':'Segoe UI','fontSize':10,'color':'#41576A'},'callout':{'fontFace':'Segoe UI Semibold','fontSize':25,'color':'#075985'}},'visualStyles':{'*':{'*':{'title':[{'fontFamily':'Segoe UI Semibold','fontSize':12,'fontColor':{'solid':{'color':'#15334B'}}}],'background':[{'show':True,'color':{'solid':{'color':'#FFFFFF'}},'transparency':0}],'border':[{'show':True,'color':{'solid':{'color':'#D8E4EA'}},'radius':7}]}},'page':{'*':{'background':[{'color':{'solid':{'color':'#F3F7FA'}},'transparency':0}]}}}}
write(ROOT/'03_Modele'/'Theme_COS360.json',theme)
themefile='COS360-'+guid('theme-v1')+'.json';write(REP/'StaticResources'/'RegisteredResources'/themefile,{**theme,'name':themefile})
report=json.loads((REP/'definition'/'report.json').read_text())
report['themeCollection']['customTheme']={'name':themefile,'type':'RegisteredResources','reportVersionAtImport':report['themeCollection']['baseTheme']['reportVersionAtImport']}
report['resourcePackages']=[p for p in report['resourcePackages'] if p.get('name')!='RegisteredResources'];report['resourcePackages'].append({'name':'RegisteredResources','type':'RegisteredResources','items':[{'name':themefile,'path':themefile,'type':'CustomTheme'}]})
write(REP/'definition'/'report.json',report)
# 15 report pages. Each page has slicers, cards, chart(s) and a cross-tab using the same semantic model.
pages=[
 ('DG | Synthèse CODIR',['Charges','Écart charges %','Absentéisme','Occupation','Réussite des flux'],('lineChart','DimDate.AnneeMois',['Charges','Budget charges']),('clusteredBarChart','DimSite.Famille',['Écart charges']),['DimSite.Famille','Charges','Écart charges','Absentéisme','Occupation','Critiques en retard']),
 ('DG | Comparaison sites',['Résultat','Coût employeur','Écart ETP','Critiques en retard','Couverture site flux'],('clusteredBarChart','DimSite.Region',['Écart charges']),('lineChart','DimDate.AnneeMois',['Résultat']),['DimSite.Site','DimSite.Famille','Écart charges','Absentéisme','Occupation']),
 ('DAF | Budget et écarts',['Charges','Budget charges','Écart charges','Écart charges %','Résultat'],('lineChart','DimDate.AnneeMois',['Charges','Budget charges']),('clusteredBarChart','DimCompte.Poste',['Écart charges']),['DimCompte.Poste','Charges','Budget charges','Écart charges','Exécution budget']),
 ('DAF | Paie et clôture',['Personnel GL','Coût employeur','Écart paie GL','Intérim','Projection annuelle'],('lineChart','DimDate.AnneeMois',['Personnel GL','Coût employeur']),('clusteredBarChart','DimSite.Famille',['Intérim','Provisions']),['DimSite.Site','Personnel GL','Coût employeur','Écart paie GL','Provisions']),
 ('DRH | Effectifs et ETP',['Effectif à date','ETP contractuels','ETP travaillés','ETP budgétés','Écart ETP'],('lineChart','DimDate.AnneeMois',['ETP travaillés','ETP budgétés']),('clusteredBarChart','DimSite.Famille',['Effectif à date']),['DimSite.Site','Effectif à date','ETP contractuels','ETP travaillés','ETP budgétés']),
 ('DRH | Absence et remplacement',['Absentéisme','Heures absence','Heures supplémentaires','Intérim','Rotation RH'],('lineChart','DimDate.AnneeMois',['Absentéisme']),('clusteredBarChart','DimSite.Famille',['Heures absence']),['DimSite.Site','Absentéisme','Heures absence','Intérim','Coût employeur']),
 ('DRH | Bilan social',['Effectif à date','Entrées RH','Sorties RH','Rotation RH','Coût employeur'],('lineChart','DimDate.AnneeMois',['Entrées RH','Sorties RH']),('clusteredBarChart','DimSite.Region',['Coût employeur']),['DimSite.Site','Effectif à date','Entrées RH','Sorties RH','Coût employeur']),
 ('OPS | Capacité et occupation',['Places ouvertes à date','Journées','Places-jours','Occupation','Occupation autorisée'],('lineChart','DimDate.AnneeMois',['Occupation','Occupation autorisée']),('clusteredColumnChart','DimSite.Famille',['Places-jours','Journées']),['DimSite.Site','Journées','Places-jours','Occupation','Coût par journée']),
 ('OPS | Parcours et services',['Admissions','Sorties','Durée séjour','Actes ambulatoires','Accompagnements'],('lineChart','DimDate.AnneeMois',['Admissions','Sorties']),('clusteredBarChart','DimSite.Famille',['Séances formation','Actes ambulatoires','Accompagnements']),['DimSite.Site','Admissions','Sorties','Transferts','Durée séjour','Actes ambulatoires','Séances formation','Accompagnements']),
 ('QUALITÉ | Risques',['Événements','Événements graves','Réclamations','Critiques en retard','Clôture à temps'],('lineChart','DimDate.AnneeMois',['Événements graves','Réclamations']),('clusteredBarChart','DimSite.Famille',['Critiques en retard']),['DimSite.Site','Événements','Événements graves','Critiques en retard','Clôture à temps']),
 ('QUALITÉ | Campagnes et actions',['Actions','Clôture à temps','Complétude campagne','Critiques en retard','Événements'],('lineChart','DimDate.AnneeMois',['Complétude campagne','Clôture à temps']),('clusteredBarChart','DimSite.Region',['Critiques en retard']),['DimSite.Site','Actions','Complétude campagne','Clôture à temps']),
 ('DSI | Services numériques',['Tickets','P1 P2','SLA','Délai médian h','Disponibilité'],('lineChart','DimDate.AnneeMois',['SLA','Disponibilité']),('clusteredBarChart','DimPriorite.Priorite',['Tickets','Backlog au 30 nov']),['DimSite.Site','Tickets','P1 P2','SLA','Délai médian h','Backlog au 30 nov']),
 ('DSI | Flux et fraîcheur',['Flux attendus','Flux valides','Réussite des flux','Rejets flux','Couverture site flux'],('lineChart','DimDate.AnneeMois',['Réussite des flux','Couverture site flux']),('clusteredBarChart','DimSource.Libelle',['Rejets flux']),['DimSource.Libelle','Flux attendus','Flux valides','Rejets flux','Fraîcheur max h','Taux rejets flux']),
 ('PLAN | Décisions et actions',['Actions ouvertes','Critiques en retard','Écart charges','Absentéisme','Réussite des flux'],('clusteredBarChart','DimDomaine.Libelle',['Actions ouvertes']),('lineChart','DimDate.AnneeMois',['Actions ouvertes']),['FaitPlanAction.Action','FaitPlanAction.Responsable','FaitPlanAction.Echeance','FaitPlanAction.Statut','FaitPlanAction.Indicateur']),
 ('DAF | Prévisions 2027',['Budget scénario 2027','Projection annuelle','Charges YTD','Charges N-1','Variation charges N-1'],('lineChart','DimDate.Annee',['Charges','Budget charges','Budget scénario 2027']),('clusteredBarChart','DimSite.Region',['Budget scénario 2027']),['DimSite.Site','Budget scénario 2027','Projection annuelle','Charges N-1']),
 ('KPI | Définitions et usages',[],None,None,['DimKPI.groupe','DimKPI.KPI','DimKPI.definition','DimKPI.limites','DimKPI.responsable'])
]
# Use report scaffold's first page schema, preserve verified schema family.
pr=REP/'definition'/'pages'; meta=json.loads((pr/'pages.json').read_text());first=meta['pageOrder'][0]
page0=json.loads((pr/first/'page.json').read_text())
import shutil
for old in pr.iterdir():
 if old.is_dir():shutil.rmtree(old)
def prop(t,c,typ): return {typ:{'Expression':{'SourceRef':{'Entity':t}},'Property':c}}
def projection(field):
 if field in M:t,c,typ='Mesures',field,'Measure'
 else:t,c=field.split('.',1);typ='Column';assert c in known[t],field
 return {'field':prop(t,c,typ),'queryRef':t+'.'+c,'nativeQueryRef':c}
def lit(s):return {'expr':{'Literal':{'Value':"'"+s.replace("'","''")+"'"}}}
def visu(folder,pg,k,type_,x,y,w,h,roles=None,title=None,txt=None):
 id=hexid(pg+'_'+str(k));z=(k+1)*1000
 v={'$schema':sc('item/report/definition/visualContainer/2.9.0'),'name':id,'position':{'x':x,'y':y,'z':z,'width':w,'height':h,'tabOrder':z},'visual':{'visualType':type_}}
 if roles:v['visual']['query']={'queryState':{r:{'projections':[projection(f) for f in fs]} for r,fs in roles.items()}}
 if title:v['visual']['visualContainerObjects']={'title':[{'properties':{'show':{'expr':{'Literal':{'Value':'true'}}},'text':lit(title)}}]}
 if txt:
  v['visual']['objects']={'general':[{'properties':{'paragraphs':[{'textRuns':[{'value':txt,'textStyle':{'fontSize':'16pt','fontFamily':'Segoe UI Semibold','color':'#075985'}}]}]}}]}
 write(folder/'visuals'/id/'visual.json',v)
orders=[]
for no,(name,cards,ch1,ch2,listing) in enumerate(pages):
 pg=hexid('page'+str(no));orders.append(pg);folder=pr/pg
 page={**page0,'name':pg,'displayName':name}
 if no==1:
  fid='Filter'+guid('site-drill').replace('-','')[:24]; fe=prop('DimSite','Site','Column')
  page['filterConfig']={'filters':[{'name':fid,'field':fe,'type':'Categorical','howCreated':'Drillthrough'}]}
  page['pageBinding']={'name':'Pod','type':'Drillthrough','parameters':[{'name':'Param_'+fid,'boundFilter':fid,'fieldExpr':fe}]}
 write(folder/'page.json',page)
 visu(folder,pg,0,'textbox',16,5,1060,51,txt='COS 360   |   '+name+'   |   DÉMONSTRATION • DONNÉES FICTIVES')
 def button(k,xx,ww,label,action,icon):
  bid=hexid(pg+'button'+str(k)); v={'$schema':sc('item/report/definition/visualContainer/2.9.0'),'name':bid,'position':{'x':xx,'y':9,'z':(k+1)*1000,'height':42,'width':ww,'tabOrder':(k+1)*1000},'visual':{'visualType':'actionButton','visualContainerObjects':{'visualLink':[{'properties':{'show':{'expr':{'Literal':{'Value':'true'}}},'type':lit(action),'tooltip':lit(label)}}]},'objects':{'icon':[{'properties':{'shapeType':lit(icon)},'selector':{'id':'default'}}],'text':[{'properties':{'show':{'expr':{'Literal':{'Value':'true'}}},'text':lit(label)},'selector':{'id':'default'}}]}}};write(folder/'visuals'/bid/'visual.json',v)
 button(19,1133,130,'Réinitialiser','ClearAllSlicers','clearAllSlicers')
 if no==1: button(18,1034,92,'Retour','Back','back')
 if name.startswith('KPI |'):
  visu(folder,pg,1,'slicer',16,66,270,95,{'Values':['DimKPI.groupe']},'Domaine')
  visu(folder,pg,2,'tableEx',16,170,1248,528,{'Values':listing},'Catalogue des indicateurs')
  continue
 for i,f in enumerate(['DimDate.Annee','DimDate.AnneeMois','DimSite.Region','DimSite.Famille','DimSite.Site']):visu(folder,pg,1+i,'slicer',16+250*i,60,238,75,{'Values':[f]},f.split('.')[-1])
 for i,card in enumerate(cards):visu(folder,pg,6+i,'card',16+250*i,145,238,100,{'Values':[card]},card)
 for i,ch in enumerate([ch1,ch2]):
  typ,cat,ys=ch;visu(folder,pg,11+i,typ,16+628*i,255,620,220,{'Category':[cat],'Y':ys},' / '.join(ys))
 visu(folder,pg,13,'tableEx',16,485,1248,216,{'Values':listing},'Détail • '+name)
meta['pageOrder']=orders;meta['activePageName']=orders[0];write(pr/'pages.json',meta)
# Build report source binding validation inventory.
pd.DataFrame([{'Page':a,'Cartes':', '.join(b),'Visuels':', '.join(x[0] for x in (c,d) if x),'Table':', '.join(e)} for a,b,c,d,e in pages]).to_csv(ROOT/'03_Modele'/'Pages.csv',index=False)
print(len(tables),'tables',len(rels),'relations',len(M),'mesures',len(pages),'pages',sum(1 for _ in pr.rglob('visual.json')),'visuels')
