create view Checked as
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
from Checked group by 1,2;