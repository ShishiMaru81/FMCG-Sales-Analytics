import random,sqlite3,json,csv,os,base64,zlib
from pathlib import Path
os.chdir(Path(__file__).parent)
random.seed(42)
db=sqlite3.connect(':memory:')
db.execute('create table Sales(Month text,Region text,Distributor text,Supervisor text,Rep text,Outlet text,Plan integer,Visits integer,Water integer,Juice integer,Soda integer,Cases integer,Revenue integer,Target integer)')
for m,season in enumerate([95,98,111,120,125,116,113,108,105,102,96,99],1):
 for i in range(480):
  r=i//120
  plan=0 if i%37==0 else (2 if i%3 else 4)
  v=0 if random.random() < (.32 if r==1 and m==9 else .065) else max(1,plan+random.choice([-1,0,0,0,1]))
  if i%103==0 and m==6:v=12
  base=(20+i%27)*season/100
  q=int(base*random.uniform(.8,1.39)*[1.04,1,.96,1.01][r]) if v and random.random()>.035 else 0
  if m==8 and i in [4,14,31,54,72]:q=550
  a,b=int(q*random.uniform(.21,.43)),int(q*random.uniform(.18,.32))
  c=q-a-b
  db.execute('insert into Sales values (?,?,?,?,?,?,?,?,?,?,?,?,?,?)',(f'2025-{m:02}', ['Dhaka','Chattogram','Khulna','Rajshahi'][r],f'D{i//60+1:02}',f'S{r+1}',f'R{i//20+1:02}',f'O{i+1:03}',plan,v,a,b,c,q,a*240+b*600+c*420,round(base*420)))
sql="""create view Checked as
with h as (select *,avg(Revenue) over(partition by Outlet order by Month rows between 3 preceding and 1 preceding) as Prior,
row_number() over(partition by Outlet order by Month) as N from Sales)
select Month,Region,Distributor,Supervisor,Rep,Outlet,Plan,Visits,Water,Juice,Soda,Cases,Revenue,Target,
(Cases>0) as Active,(Cases>0 and Plan=0) as Missing,
(Visits>2*max(Plan,1)) as Abnormal,
(N>=4 and Prior>0 and Revenue>2*Prior) as Spike
from h;
create view Payouts as
with t as (select Month,Region,Distributor,sum(Revenue) as Actual,sum(Target) as Goal from Checked group by 1,2,3)
select *,case when Actual*100>=105*Goal then 2 when Actual>=Goal then 1 else 0 end as Rate from t;
create view Monthly as
select Month,Region,sum(Revenue) as SalesBDT,sum(Target) as TargetBDT,sum(Revenue)-sum(Target) as Gap,
sum(Active) as Buyers,sum(Missing) as NoFrequency,sum(Spike) as Flags, sum(Visits>0) as Reached
from Checked group by 1,2;"""
Path('analysis.sql').write_text(sql)
db.executescript(sql)
def export(view):
 cur=db.execute('select * from '+view+' order by 1,2,3')
 cols=[j[0] for j in cur.description];rows=cur.fetchall()
 with open(view+'.csv','w',newline='') as f:csv.writer(f).writerows([cols]+rows)
 return cols,rows
cols,rows=export('Checked')
export('Monthly');export('Payouts')
assert len(rows)==len(set((r[0],r[5]) for r in rows))==5760
assert all(sum(r[8:11])==r[11] and r[8]*240+r[9]*600+r[10]*420==r[12] for r in rows)
assert db.execute('select sum(Actual) from Payouts').fetchone()[0]==sum(r[12] for r in rows)
print(db.execute('select sum(Revenue),sum(Target),sum(Missing),sum(Spike),sum(Abnormal),sum(Cases),count(distinct case when Active then Outlet end) from Checked').fetchone())
print(db.execute('select * from Monthly order by Gap limit 2').fetchall(),db.execute("select * from Monthly where Region='Chattogram' and Month='2025-08'").fetchall())
print(db.execute('select sum(Actual*Rate)/100. from Payouts').fetchone())
Path('Dashboard.html').write_text(Path('template.html').read_text(encoding='utf8').replace('DATA_HERE',json.dumps(rows,separators=(',',':'))),encoding='utf8')
import powerbi
powerbi.build(cols,rows)

