import json,base64,zlib
from pathlib import Path
def build(cols,rows):
 def save(path,obj,schema=''):
  f=Path(path);f.parent.mkdir(exist_ok=True,parents=True)
  if schema:obj['$schema']='https://developer.microsoft.com/json-schemas/fabric/item/report/definition/'+schema+'/schema.json'
  f.write_text(json.dumps(obj,indent=2),encoding='utf8')
 save('Sales.pbip',dict(version='1.0',artifacts=[dict(report=dict(path='Sales.Report'))],settings=dict(enableAutoRecovery=True)))
 save('Sales.SemanticModel/definition.pbism',dict(version='1.0',settings={}))
 blob=zlib.compress(json.dumps(rows,separators=(',',':')).encode())[2:-4]
 assert json.loads(zlib.decompress(blob,-15))==[list(r) for r in rows]
 b=base64.b64encode(blob).decode()
 data=' & '.join('"'+b[i:i+12000]+'"' for i in range(0,len(b),12000))
 types=', '.join(c+' = '+('text' if i<6 else 'number') for i,c in enumerate(cols))
 expr='let Rows = Json.Document(Binary.Decompress(Binary.FromText('+data+', BinaryEncoding.Base64), Compression.Deflate)), Output = Table.FromRows(Rows, type table ['+types+']) in Output'
 measures={'Sales BDT':'SUM(Fact[Revenue])','Target BDT':'SUM(Fact[Target])','Variance BDT':'[Sales BDT] - [Target BDT]','Attainment':'DIVIDE([Sales BDT],[Target BDT])','Reach':'DIVIDE(COUNTROWS(FILTER(Fact,Fact[Visits]>0)),COUNTROWS(Fact))','Buyers':'CALCULATE(DISTINCTCOUNT(Fact[Outlet]),Fact[Active]=1)','Cases per buyer':'DIVIDE(SUM(Fact[Cases]),[Buyers])','Missing frequency':'SUM(Fact[Missing])','Sales spikes':'SUM(Fact[Spike])','Abnormal calls':'SUM(Fact[Abnormal])','Reps':'DISTINCTCOUNT(Fact[Rep])','Span of control':'DIVIDE([Reps],DISTINCTCOUNT(Fact[Supervisor]))','Distributor payout':'SUMX(SUMMARIZE(Fact,Fact[Month],Fact[Distributor]),VAR V = [Sales BDT] VAR T = [Target BDT] RETURN V * SWITCH(TRUE(),V * 100 >= 105 * T,0.02,V >= T,0.01,0))'}
 table=dict(name='Fact',columns=[dict(name=c,dataType='string' if i<6 else 'int64',sourceColumn=c,summarizeBy='none' if i<6 else 'sum') for i,c in enumerate(cols)],partitions=[dict(name='Fact',mode='import',source=dict(type='m',expression=expr))],measures=[dict(name=k,expression=v,formatString='0.0%' if k in ['Reach','Attainment'] else '#,0.00' if k in ['Distributor payout','Cases per buyer'] else '#,0') for k,v in measures.items()])
 save('Sales.SemanticModel/model.bim',dict(compatibilityLevel=1567,model=dict(culture='en-US',tables=[table],defaultPowerBIDataSourceVersion='powerBI_V3')))
 save('Sales.Report/definition.pbir',dict(version='4.0',datasetReference=dict(byPath=dict(path='../Sales.SemanticModel'))))
 root='Sales.Report/definition/'
 save(root+'version.json',dict(version='2.0.0'),'versionMetadata/1.0.0')
 save(root+'report.json',dict(themeCollection=dict(baseTheme=dict(name='CY24SU10',reportVersionAtImport='5.59',type='SharedResources'))),'report/1.0.0')
 page='a0102030405060708090'
 save(root+'pages/pages.json',dict(pageOrder=[page],activePageName=page),'pagesMetadata/1.0.0')
 root+='pages/'+page+'/'
 save(root+'page.json',dict(name=page,displayName='Bangladesh | Simulated sales 2025',displayOption='FitToPage',height=800,width=1280),'page/1.0.0')
 def field(k):
  assert k in measures or k in cols
  return dict(field={('Measure' if k in measures else 'Column'):dict(Expression=dict(SourceRef=dict(Entity='Fact')),Property=k)},queryRef='Fact.'+k,nativeQueryRef=k)
 def visual(i,kind,x,y,w,h,**roles):
  n=f'{i:020x}'
  q={k:dict(projections=[field(f) for f in v]) for k,v in roles.items()}
  save(root+'visuals/'+n+'/visual.json',dict(name=n,position=dict(x=x,y=y,width=w,height=h,z=i,tabOrder=i),visual=dict(visualType=kind,query=dict(queryState=q),drillFilterOtherVisuals=True)),'visualContainer/1.0.0')
 for i,m in enumerate(['Sales BDT','Target BDT','Attainment','Variance BDT','Reach']):visual(i+1,'card',i*255,5,250,122,Values=[m])
 visual(6,'lineChart',10,135,735,320,Category=['Month'],Y=['Sales BDT','Target BDT'])
 visual(7,'clusteredBarChart',755,135,510,320,Category=['Region'],Y=['Sales BDT','Target BDT'])
 visual(8,'tableEx',12,465,1250,320,Values=['Distributor','Region','Buyers','Cases per buyer','Attainment','Missing frequency','Sales spikes','Abnormal calls','Distributor payout'])
 for p in Path('.').rglob('*'):
  if p.suffix in ['.json','.pbip','.pbir','.pbism','.bim']:json.loads(p.read_text())


