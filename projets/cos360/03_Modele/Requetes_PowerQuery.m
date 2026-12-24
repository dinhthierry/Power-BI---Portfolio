// Paramètre DataRoot (modifier avant actualisation)
"C:\COS360\02_Data\valides" meta [IsParameterQuery=true, Type="Text", IsParameterQueryRequired=true]

// DimAffectation
let
  Source = Csv.Document(File.Contents(DataRoot & "\" & "DimAffectation.csv"), [Delimiter=",", Encoding=65001, QuoteStyle=QuoteStyle.Csv]),
  Headers = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),
  Nullables = Table.ReplaceValue(Headers,"",null,Replacer.ReplaceValue,Table.ColumnNames(Headers)),
  Typed = Table.TransformColumnTypes(Nullables, {{"Affectation", type text}, {"Salarie", type text}, {"Site", type text}, {"FTE", type number}, {"Debut", type date}, {"Fin", type date}, {"Categorie", type text}, {"Part", type number}, {"ETPContractuel", type number}}, "en-US")
in
  Typed

// DimCompte
let
  Source = Csv.Document(File.Contents(DataRoot & "\" & "DimCompte.csv"), [Delimiter=",", Encoding=65001, QuoteStyle=QuoteStyle.Csv]),
  Headers = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),
  Nullables = Table.ReplaceValue(Headers,"",null,Replacer.ReplaceValue,Table.ColumnNames(Headers)),
  Typed = Table.TransformColumnTypes(Nullables, {{"Compte", type text}, {"Poste", type text}, {"Nature", type text}}, "en-US")
in
  Typed

// DimDate
let
  Source = Csv.Document(File.Contents(DataRoot & "\" & "DimDate.csv"), [Delimiter=",", Encoding=65001, QuoteStyle=QuoteStyle.Csv]),
  Headers = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),
  Nullables = Table.ReplaceValue(Headers,"",null,Replacer.ReplaceValue,Table.ColumnNames(Headers)),
  Typed = Table.TransformColumnTypes(Nullables, {{"Date", type date}, {"Annee", Int64.Type}, {"Mois", Int64.Type}, {"AnneeMois", type text}, {"Trimestre", type text}, {"Ouvre", Int64.Type}}, "en-US")
in
  Typed

// DimDomaine
let
  Source = Csv.Document(File.Contents(DataRoot & "\" & "DimDomaine.csv"), [Delimiter=",", Encoding=65001, QuoteStyle=QuoteStyle.Csv]),
  Headers = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),
  Nullables = Table.ReplaceValue(Headers,"",null,Replacer.ReplaceValue,Table.ColumnNames(Headers)),
  Typed = Table.TransformColumnTypes(Nullables, {{"Domaine", type text}, {"Libelle", type text}}, "en-US")
in
  Typed

// DimKPI
let
  Source = Csv.Document(File.Contents(DataRoot & "\" & "DimKPI.csv"), [Delimiter=",", Encoding=65001, QuoteStyle=QuoteStyle.Csv]),
  Headers = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),
  Nullables = Table.ReplaceValue(Headers,"",null,Replacer.ReplaceValue,Table.ColumnNames(Headers)),
  Typed = Table.TransformColumnTypes(Nullables, {{"KPI", type text}, {"groupe", type text}, {"definition", type text}, {"limites", type text}, {"responsable", type text}}, "en-US")
in
  Typed

// DimPriorite
let
  Source = Csv.Document(File.Contents(DataRoot & "\" & "DimPriorite.csv"), [Delimiter=",", Encoding=65001, QuoteStyle=QuoteStyle.Csv]),
  Headers = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),
  Nullables = Table.ReplaceValue(Headers,"",null,Replacer.ReplaceValue,Table.ColumnNames(Headers)),
  Typed = Table.TransformColumnTypes(Nullables, {{"Priorite", type text}, {"Libelle", type text}}, "en-US")
in
  Typed

// DimSalarie
let
  Source = Csv.Document(File.Contents(DataRoot & "\" & "DimSalarie.csv"), [Delimiter=",", Encoding=65001, QuoteStyle=QuoteStyle.Csv]),
  Headers = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),
  Nullables = Table.ReplaceValue(Headers,"",null,Replacer.ReplaceValue,Table.ColumnNames(Headers)),
  Typed = Table.TransformColumnTypes(Nullables, {{"Salarie", type text}, {"Debut", type date}, {"Fin", type date}, {"Categorie", type text}, {"FTE", type number}}, "en-US")
in
  Typed

// DimSite
let
  Source = Csv.Document(File.Contents(DataRoot & "\" & "DimSite.csv"), [Delimiter=",", Encoding=65001, QuoteStyle=QuoteStyle.Csv]),
  Headers = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),
  Nullables = Table.ReplaceValue(Headers,"",null,Replacer.ReplaceValue,Table.ColumnNames(Headers)),
  Typed = Table.TransformColumnTypes(Nullables, {{"Site", type text}, {"Libelle", type text}, {"Region", type text}, {"Famille", type text}, {"CentreCout", type text}, {"CapaciteAutorisee", Int64.Type}}, "en-US")
in
  Typed

// DimSource
let
  Source = Csv.Document(File.Contents(DataRoot & "\" & "DimSource.csv"), [Delimiter=",", Encoding=65001, QuoteStyle=QuoteStyle.Csv]),
  Headers = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),
  Nullables = Table.ReplaceValue(Headers,"",null,Replacer.ReplaceValue,Table.ColumnNames(Headers)),
  Typed = Table.TransformColumnTypes(Nullables, {{"Source", type text}, {"Libelle", type text}}, "en-US")
in
  Typed

// DimVersion
let
  Source = Csv.Document(File.Contents(DataRoot & "\" & "DimVersion.csv"), [Delimiter=",", Encoding=65001, QuoteStyle=QuoteStyle.Csv]),
  Headers = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),
  Nullables = Table.ReplaceValue(Headers,"",null,Replacer.ReplaceValue,Table.ColumnNames(Headers)),
  Typed = Table.TransformColumnTypes(Nullables, {{"Version", type text}, {"Libelle", type text}}, "en-US")
in
  Typed

// FaitActionQualite
let
  Source = Csv.Document(File.Contents(DataRoot & "\" & "FaitActionQualite.csv"), [Delimiter=",", Encoding=65001, QuoteStyle=QuoteStyle.Csv]),
  Headers = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),
  Nullables = Table.ReplaceValue(Headers,"",null,Replacer.ReplaceValue,Table.ColumnNames(Headers)),
  Typed = Table.TransformColumnTypes(Nullables, {{"Id", type text}, {"Evenement", type text}, {"Site", type text}, {"Date", type date}, {"Echeance", type date}, {"Cloture", type date}, {"Criticite", type text}, {"Responsable", type text}}, "en-US")
in
  Typed

// FaitActivite
let
  Source = Csv.Document(File.Contents(DataRoot & "\" & "FaitActivite.csv"), [Delimiter=",", Encoding=65001, QuoteStyle=QuoteStyle.Csv]),
  Headers = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),
  Nullables = Table.ReplaceValue(Headers,"",null,Replacer.ReplaceValue,Table.ColumnNames(Headers)),
  Typed = Table.TransformColumnTypes(Nullables, {{"Id", type text}, {"Site", type text}, {"Date", type date}, {"Unite", type text}, {"Journees", Int64.Type}, {"Actes", Int64.Type}}, "en-US")
in
  Typed

// FaitBudget
let
  Source = Csv.Document(File.Contents(DataRoot & "\" & "FaitBudget.csv"), [Delimiter=",", Encoding=65001, QuoteStyle=QuoteStyle.Csv]),
  Headers = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),
  Nullables = Table.ReplaceValue(Headers,"",null,Replacer.ReplaceValue,Table.ColumnNames(Headers)),
  Typed = Table.TransformColumnTypes(Nullables, {{"Id", type text}, {"Site", type text}, {"Date", type date}, {"Compte", type text}, {"Version", type text}, {"Budget", type number}}, "en-US")
in
  Typed

// FaitCampagne
let
  Source = Csv.Document(File.Contents(DataRoot & "\" & "FaitCampagne.csv"), [Delimiter=",", Encoding=65001, QuoteStyle=QuoteStyle.Csv]),
  Headers = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),
  Nullables = Table.ReplaceValue(Headers,"",null,Replacer.ReplaceValue,Table.ColumnNames(Headers)),
  Typed = Table.TransformColumnTypes(Nullables, {{"Id", type text}, {"Site", type text}, {"Date", type date}, {"ChampsRequis", Int64.Type}, {"ChampsValides", Int64.Type}}, "en-US")
in
  Typed

// FaitCapacite
let
  Source = Csv.Document(File.Contents(DataRoot & "\" & "FaitCapacite.csv"), [Delimiter=",", Encoding=65001, QuoteStyle=QuoteStyle.Csv]),
  Headers = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),
  Nullables = Table.ReplaceValue(Headers,"",null,Replacer.ReplaceValue,Table.ColumnNames(Headers)),
  Typed = Table.TransformColumnTypes(Nullables, {{"Id", type text}, {"Site", type text}, {"Date", type date}, {"PlacesAutorisees", Int64.Type}, {"PlacesOuvertes", Int64.Type}}, "en-US")
in
  Typed

// FaitComptabilite
let
  Source = Csv.Document(File.Contents(DataRoot & "\" & "FaitComptabilite.csv"), [Delimiter=",", Encoding=65001, QuoteStyle=QuoteStyle.Csv]),
  Headers = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),
  Nullables = Table.ReplaceValue(Headers,"",null,Replacer.ReplaceValue,Table.ColumnNames(Headers)),
  Typed = Table.TransformColumnTypes(Nullables, {{"Id", type text}, {"Site", type text}, {"Date", type date}, {"Compte", type text}, {"CentreCout", type text}, {"Debit", type number}, {"Credit", type number}}, "en-US")
in
  Typed

// FaitDisponibilite
let
  Source = Csv.Document(File.Contents(DataRoot & "\" & "FaitDisponibilite.csv"), [Delimiter=",", Encoding=65001, QuoteStyle=QuoteStyle.Csv]),
  Headers = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),
  Nullables = Table.ReplaceValue(Headers,"",null,Replacer.ReplaceValue,Table.ColumnNames(Headers)),
  Typed = Table.TransformColumnTypes(Nullables, {{"Id", type text}, {"Site", type text}, {"Date", type date}, {"HeuresObservees", Int64.Type}, {"HeuresIndisponibles", type number}}, "en-US")
in
  Typed

// FaitEffectif
let
  Source = Csv.Document(File.Contents(DataRoot & "\" & "FaitEffectif.csv"), [Delimiter=",", Encoding=65001, QuoteStyle=QuoteStyle.Csv]),
  Headers = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),
  Nullables = Table.ReplaceValue(Headers,"",null,Replacer.ReplaceValue,Table.ColumnNames(Headers)),
  Typed = Table.TransformColumnTypes(Nullables, {{"Id", type text}, {"Affectation", type text}, {"Salarie", type text}, {"Site", type text}, {"Date", type date}, {"ActifFin", Int64.Type}, {"ETPFin", type number}, {"ETPTravaille", type number}}, "en-US")
in
  Typed

// FaitEvenement
let
  Source = Csv.Document(File.Contents(DataRoot & "\" & "FaitEvenement.csv"), [Delimiter=",", Encoding=65001, QuoteStyle=QuoteStyle.Csv]),
  Headers = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),
  Nullables = Table.ReplaceValue(Headers,"",null,Replacer.ReplaceValue,Table.ColumnNames(Headers)),
  Typed = Table.TransformColumnTypes(Nullables, {{"Evenement", type text}, {"Site", type text}, {"Date", type date}, {"Type", type text}, {"Gravite", type text}}, "en-US")
in
  Typed

// FaitFlux
let
  Source = Csv.Document(File.Contents(DataRoot & "\" & "FaitFlux.csv"), [Delimiter=",", Encoding=65001, QuoteStyle=QuoteStyle.Csv]),
  Headers = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),
  Nullables = Table.ReplaceValue(Headers,"",null,Replacer.ReplaceValue,Table.ColumnNames(Headers)),
  Typed = Table.TransformColumnTypes(Nullables, {{"Id", type text}, {"Site", type text}, {"Date", type date}, {"Source", type text}, {"Statut", type text}, {"LignesRecues", Int64.Type}, {"Rejets", Int64.Type}, {"Valide", Int64.Type}, {"FraicheurH", Int64.Type}}, "en-US")
in
  Typed

// FaitMouvement
let
  Source = Csv.Document(File.Contents(DataRoot & "\" & "FaitMouvement.csv"), [Delimiter=",", Encoding=65001, QuoteStyle=QuoteStyle.Csv]),
  Headers = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),
  Nullables = Table.ReplaceValue(Headers,"",null,Replacer.ReplaceValue,Table.ColumnNames(Headers)),
  Typed = Table.TransformColumnTypes(Nullables, {{"Id", type text}, {"Episode", type text}, {"Site", type text}, {"Date", type date}, {"TypeMouvement", type text}, {"DureeJours", Int64.Type}}, "en-US")
in
  Typed

// FaitMouvementRH
let
  Source = Csv.Document(File.Contents(DataRoot & "\" & "FaitMouvementRH.csv"), [Delimiter=",", Encoding=65001, QuoteStyle=QuoteStyle.Csv]),
  Headers = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),
  Nullables = Table.ReplaceValue(Headers,"",null,Replacer.ReplaceValue,Table.ColumnNames(Headers)),
  Typed = Table.TransformColumnTypes(Nullables, {{"Id", type text}, {"Salarie", type text}, {"Site", type text}, {"Date", type date}, {"Type", type text}}, "en-US")
in
  Typed

// FaitPaie
let
  Source = Csv.Document(File.Contents(DataRoot & "\" & "FaitPaie.csv"), [Delimiter=",", Encoding=65001, QuoteStyle=QuoteStyle.Csv]),
  Headers = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),
  Nullables = Table.ReplaceValue(Headers,"",null,Replacer.ReplaceValue,Table.ColumnNames(Headers)),
  Typed = Table.TransformColumnTypes(Nullables, {{"Id", type text}, {"Affectation", type text}, {"Salarie", type text}, {"Site", type text}, {"Date", type date}, {"Rubrique", type text}, {"Montant", type number}}, "en-US")
in
  Typed

// FaitPlanAction
let
  Source = Csv.Document(File.Contents(DataRoot & "\" & "FaitPlanAction.csv"), [Delimiter=",", Encoding=65001, QuoteStyle=QuoteStyle.Csv]),
  Headers = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),
  Nullables = Table.ReplaceValue(Headers,"",null,Replacer.ReplaceValue,Table.ColumnNames(Headers)),
  Typed = Table.TransformColumnTypes(Nullables, {{"Id", type text}, {"Domaine", type text}, {"Site", type text}, {"Date", type date}, {"Action", type text}, {"Responsable", type text}, {"Echeance", type date}, {"Statut", type text}, {"Indicateur", type text}}, "en-US")
in
  Typed

// FaitPlanETP
let
  Source = Csv.Document(File.Contents(DataRoot & "\" & "FaitPlanETP.csv"), [Delimiter=",", Encoding=65001, QuoteStyle=QuoteStyle.Csv]),
  Headers = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),
  Nullables = Table.ReplaceValue(Headers,"",null,Replacer.ReplaceValue,Table.ColumnNames(Headers)),
  Typed = Table.TransformColumnTypes(Nullables, {{"Id", type text}, {"Site", type text}, {"Date", type date}, {"ETPBudget", type number}}, "en-US")
in
  Typed

// FaitTemps
let
  Source = Csv.Document(File.Contents(DataRoot & "\" & "FaitTemps.csv"), [Delimiter=",", Encoding=65001, QuoteStyle=QuoteStyle.Csv]),
  Headers = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),
  Nullables = Table.ReplaceValue(Headers,"",null,Replacer.ReplaceValue,Table.ColumnNames(Headers)),
  Typed = Table.TransformColumnTypes(Nullables, {{"Id", type text}, {"Affectation", type text}, {"Salarie", type text}, {"Site", type text}, {"Date", type date}, {"HeuresTheoriques", type number}, {"HeuresAbsence", type number}, {"HeuresSup", type number}, {"HeuresTravaillees", type number}, {"Motif", type text}}, "en-US")
in
  Typed

// FaitTicket
let
  Source = Csv.Document(File.Contents(DataRoot & "\" & "FaitTicket.csv"), [Delimiter=",", Encoding=65001, QuoteStyle=QuoteStyle.Csv]),
  Headers = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),
  Nullables = Table.ReplaceValue(Headers,"",null,Replacer.ReplaceValue,Table.ColumnNames(Headers)),
  Typed = Table.TransformColumnTypes(Nullables, {{"Id", type text}, {"Site", type text}, {"Date", type date}, {"Priorite", type text}, {"Service", type text}, {"SLAHeures", Int64.Type}, {"RetablissementH", type number}, {"Retabli", Int64.Type}, {"DansSLA", Int64.Type}, {"EligibleSLA", Int64.Type}}, "en-US")
in
  Typed