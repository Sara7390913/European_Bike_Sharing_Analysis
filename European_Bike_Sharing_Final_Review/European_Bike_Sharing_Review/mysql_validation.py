"""Import prepared course data into a real MySQL server; verify all joins against Pandas.
Run once with --load, later without it. No user passwords are written to files.
"""
from pathlib import Path
import argparse
from getpass import getpass
import numpy as np
import pandas as pd
from sqlalchemy import create_engine, text
from sqlalchemy.engine import URL

ROOT=Path(__file__).resolve().parent
parser=argparse.ArgumentParser()
parser.add_argument('--host',default='127.0.0.1')
parser.add_argument('--port',default=3306,type=int)
parser.add_argument('--user',default='root')
parser.add_argument('--socket',default=None,help='Local Unix socket for isolated test service only')
parser.add_argument('--load',action='store_true',help='Create and populate dedicated course database if empty')
args=parser.parse_args()
password='' if args.socket else getpass('MySQL password: ')
query={'unix_socket':args.socket} if args.socket else {}
url=URL.create('mysql+pymysql',username=args.user,password=password,host=args.host,port=args.port,query=query)
base=create_engine(url)
if args.load:
    with base.connect() as con:
        for statement in (ROOT/'sql/schema.sql').read_text().split(';'):
            if statement.strip(): con.execute(text(statement))
        con.commit()
engine=create_engine(url.set(database='bike_sharing_course'))
base.dispose()
cities=pd.read_csv(ROOT/'data/cities.csv')[['city_id','name','country','timezone']]
daily=pd.read_csv(ROOT/'data/daily_trips.csv',parse_dates=['day'])
hourly=pd.read_csv(ROOT/'data/hourly_trips.csv')
if args.load:
    with engine.begin() as con:
        if any(con.execute(text(f'SELECT COUNT(*) FROM {table}')).scalar() for table in ('cities','daily_trips','hourly_trips')):
            raise RuntimeError('Course database is not empty. Run without --load to verify. No rows were removed.')
        for name,frame in [('cities',cities),('daily_trips',daily),('hourly_trips',hourly)]:
            frame.to_sql(name,con,if_exists='append',index=False,method='multi',chunksize=1000)

with engine.connect() as con:
    version=con.execute(text('SELECT VERSION()')).scalar()
    sql_daily=pd.read_sql(text('SELECT * FROM daily_trips'), con, parse_dates=['day'])
    sql_hour=pd.read_sql(text('SELECT * FROM hourly_trips'), con)
    sql_cities=pd.read_sql(text('SELECT * FROM cities'),con)
    sql_month=pd.read_sql(text((ROOT/'sql/monthly_totals.sql').read_text()),con)
    sql_city=pd.read_sql(text((ROOT/'sql/city_totals.sql').read_text()),con)
    sql_type=pd.read_sql(text((ROOT/'sql/propulsion_totals.sql').read_text()),con)

def aligned(left,right,keys):
    return left.sort_values(keys).reset_index(drop=True),right.sort_values(keys).reset_index(drop=True)

a,b=aligned(daily,sql_daily,['city_id','day','propulsion'])
assert len(a)==len(b) and np.array_equal(a[['city_id','day','propulsion']].to_numpy(),b[['city_id','day','propulsion']].to_numpy())
assert np.array_equal(a.trips,b.trips)
for name in ['duration_min_sum','distance_km_sum']:
    assert np.allclose(a[name],b[name],rtol=1e-12,atol=1e-8), name
c,d=aligned(hourly,sql_hour,['hour','propulsion']); assert np.array_equal(c[['hour','propulsion']].to_numpy(),d[['hour','propulsion']].to_numpy()) and np.array_equal(c.trips,d.trips)
e,f=aligned(cities,sql_cities,['city_id']); assert np.array_equal(e.to_numpy(),f.to_numpy())
expected_month=daily.assign(year=daily.day.dt.year,month=daily.day.dt.month).groupby(['year','month'],as_index=False).trips.sum()
expected_city=daily.groupby('city_id',as_index=False).agg(trips=('trips','sum'),observed_days=('day','nunique'))
expected_type=daily.groupby('propulsion',as_index=False).agg(trips=('trips','sum'),duration_min_sum=('duration_min_sum','sum'),distance_km_sum=('distance_km_sum','sum'))
expected_type['mean_duration_min']=expected_type.duration_min_sum/expected_type.trips
expected_type['mean_distance_km']=expected_type.distance_km_sum/expected_type.trips
for expected,actual,keys,columns in [(expected_month,sql_month,['year','month'],['trips']),(expected_city,sql_city,['city_id'],['trips','observed_days']),(expected_type,sql_type,['propulsion'],['trips','mean_duration_min','mean_distance_km'])]:
    a1,b1=aligned(expected,actual,keys)
    assert len(a1)==len(b1) and np.array_equal(a1[keys].to_numpy(),b1[keys].to_numpy())
    for col in columns: assert np.allclose(a1[col].astype(float),b1[col].astype(float),rtol=1e-12,atol=1e-8), col
print(f'MySQL server: {version}')
print(f'City reference rows matched: {len(cities):,}')
print(f'City/day/propulsion keys and values matched: {len(daily):,}')
print(f'Hour/propulsion keys and values matched: {len(hourly):,}')
print(f'Monthly totals matched: {len(sql_month):,}')
print(f'City and propulsion aggregations matched: {len(sql_city):,} cities, {len(sql_type)} categories')
print(f'Total trips matched exactly: {daily.trips.sum():,}')
for col in ['duration_min_sum','distance_km_sum']:
    print(f'{col} max absolute difference: {np.abs(a[col]-b[col]).max():.10g}')
print('PASS: all comparisons succeeded; no trip counts were changed.')
engine.dispose()
