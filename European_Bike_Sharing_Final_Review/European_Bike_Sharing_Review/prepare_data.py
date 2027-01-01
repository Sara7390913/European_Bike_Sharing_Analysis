"""Rebuild the prepared tables from the original TUM full CSVs (not the first 1,000 rows).
Usage: python prepare_data.py --source path/to/unzipped/dataset
Chunking keeps RAM usage reasonable; analytical cells are in the notebook.
"""
from pathlib import Path
import argparse, json
from collections import defaultdict
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent
PARSER = argparse.ArgumentParser()
PARSER.add_argument('--source', required=True, type=Path)
PARSER.add_argument('--chunksize', type=int, default=500_000)
args = PARSER.parse_args()
source = args.source
out = ROOT / 'data'
out.mkdir(exist_ok=True)

cities = pd.read_csv(source / 'cities.csv').rename(columns={'id':'city_id'})
bikes = pd.read_csv(source / 'bikes.csv').rename(columns={'id':'bike_id'})
types = pd.read_csv(source / 'bike_types.csv').rename(columns={'id':'bike_type_id'})
assert cities.city_id.is_unique and bikes.bike_id.is_unique and types.bike_type_id.is_unique
city_zone = cities.set_index('city_id').timezone
bike_type = bikes.merge(types[['bike_type_id','propulsion_type']], on='bike_type_id', how='left', validate='many_to_one').set_index('bike_id').propulsion_type
city_lookup = set(cities.city_id)
cities.to_csv(out / 'cities.csv', index=False)

raw_rows = 0
missing = None
hashes, daily_parts, hour_parts, battery_parts, samples, arrays, group_arrays = [], [], [], [], [], [], defaultdict(list)
active_bikes = defaultdict(set)
checks = defaultdict(int)
rng = np.random.default_rng(42)
# Pass through every original trip. No sampling for totals, quality, descriptive stats, or correlation.
for raw in pd.read_csv(source / 'trips.csv', chunksize=args.chunksize):
    n = len(raw)
    raw_rows += n
    missing = raw.isna().sum() if missing is None else missing + raw.isna().sum()
    hashes.append(pd.util.hash_pandas_object(raw, index=False).to_numpy())
    start = pd.to_datetime(raw.time_start, unit='s', utc=True, errors='coerce')
    valid_date = start.notna()
    valid_city = raw.city_id.isin(city_lookup)
    valid_measure = (raw.duration.gt(0) & raw.distance.gt(0) & np.isfinite(raw.duration) & np.isfinite(raw.distance))
    valid_coords = raw.lon_start.between(-180,180) & raw.lon_end.between(-180,180) & raw.lat_start.between(-90,90) & raw.lat_end.between(-90,90)
    valid_bike = raw.bike_id.notna()
    for name, mask in [('invalid_date',~valid_date),('unknown_city',~valid_city),('nonpositive_or_nonfinite_measure',~valid_measure),('invalid_coordinates',~valid_coords),('missing_bike_id',~valid_bike)]:
        checks[name] += int(mask.sum())
    checks['invalid_battery_start'] += int((raw.battery_start.notna() & ~raw.battery_start.between(0,100)).sum())
    checks['invalid_battery_end'] += int((raw.battery_end.notna() & ~raw.battery_end.between(0,100)).sum())
    valid = valid_date & valid_city & valid_measure & valid_coords & valid_bike
    checks['excluded_core_rows'] += int((~valid).sum())
    if not valid.any(): continue
    t = raw.loc[valid, ['bike_id','city_id','duration','distance','battery_start','battery_end','station_id_start','station_id_end']].copy()
    t['propulsion'] = t.bike_id.map(bike_type).map({'human':'human','electric_assist':'electric'}) .fillna('unknown')
    # Local time, using the source's timezone for each scheme. DST handled by tz_convert.
    zones = t.city_id.map(city_zone)
    local = pd.Series(pd.NaT, index=t.index, dtype='datetime64[ns]')
    for zone, index in zones.groupby(zones).groups.items():
        local.loc[index] = start.loc[index].dt.tz_convert(zone).dt.tz_localize(None)
    assert local.notna().all(), 'Missing or invalid timezone mapping'
    t['day'] = local.dt.normalize()
    t['hour'] = local.dt.hour
    t['duration_min'] = t.duration / 60
    t['distance_km'] = t.distance / 1000
    t['start_missing'] = t.station_id_start.isna()
    t['end_missing'] = t.station_id_end.isna()
    t['battery_start_known'] = t.battery_start.between(0,100)
    t['battery_end_known'] = t.battery_end.between(0,100)
    t['battery_pair_known'] = t.battery_start_known & t.battery_end_known
    t['battery_change'] = (t.battery_start-t.battery_end).where(t.battery_pair_known)
    daily_parts.append(t.groupby(['city_id','day','propulsion'], as_index=False).agg(trips=('bike_id','size'),duration_min_sum=('duration_min','sum'),distance_km_sum=('distance_km','sum')))
    hour_parts.append(t.groupby(['hour','propulsion'], as_index=False).agg(trips=('bike_id','size')))
    battery_parts.append(t.groupby('propulsion', as_index=False).agg(trips=('bike_id','size'),missing_start_station=('start_missing','sum'),missing_end_station=('end_missing','sum'),known_start_battery=('battery_start_known','sum'),known_end_battery=('battery_end_known','sum'),known_battery_pairs=('battery_pair_known','sum'),battery_change_sum=('battery_change','sum')))
    for city, values in t.groupby('city_id').bike_id.unique().items(): active_bikes[city].update(values.tolist())
    arr = t[['duration_min','distance_km']].to_numpy(copy=True)
    arrays.append(arr)
    for cat, g in t.groupby('propulsion'):
        group_arrays[cat].append(g[['duration_min','distance_km']].to_numpy(copy=True))
    # Independent random draw per row; reproducible with fixed seed. Used only for plots.
    selected = rng.random(len(t)) < 0.0015
    samples.append(t.loc[selected, ['city_id','propulsion','duration_min','distance_km','day','hour']].copy())
    if len(hashes) % 10 == 0: print(f'Scanned {raw_rows:,} rows',flush=True)

hash_values = np.concatenate(hashes)
duplicate_hash_candidates = int(pd.Series(hash_values).duplicated().sum())
# A repeat hash is a candidate, not proof; do not silently discard or double count it.
# For this source release, the check is expected to find none. Stop and investigate otherwise.
if duplicate_hash_candidates:
    raise ValueError(f'{duplicate_hash_candidates} repeated raw-row hash candidates: investigate exact rows before proceeding.')

daily = pd.concat(daily_parts).groupby(['city_id','day','propulsion'],as_index=False).sum(numeric_only=True)
hours = pd.concat(hour_parts).groupby(['hour','propulsion'],as_index=False).sum(numeric_only=True)
battery = pd.concat(battery_parts).groupby('propulsion',as_index=False).sum(numeric_only=True)
sample = pd.concat(samples, ignore_index=True)
arr = np.concatenate(arrays)
clean_rows = len(arr)
assert raw_rows-clean_rows == checks['excluded_core_rows']
assert daily.trips.sum() == hours.trips.sum() == battery.trips.sum() == clean_rows

# Exact global descriptive statistics and IQR on all eligible trips, not the plotting sample.
stat_records = []
for i, metric in enumerate(['duration_min','distance_km']):
    s = pd.Series(arr[:,i], name=metric)
    q1,q3 = s.quantile([.25,.75]); iqr=q3-q1; lo=q1-1.5*iqr; hi=q3+1.5*iqr
    stat_records.append(dict(metric=metric,count=len(s),total=s.sum(),mean=s.mean(),median=s.median(),mode=s.mode().iloc[0],minimum=s.min(),maximum=s.max(),range=s.max()-s.min(),q1=q1,q3=q3,iqr=iqr,std=s.std(),variance=s.var(),skew=s.skew(),kurtosis=s.kurt(),lower_limit=lo,upper_limit=hi,outliers=int(((s<lo)|(s>hi)).sum())))
stat = pd.DataFrame(stat_records)
stat['outlier_pct']=100*stat.outliers/stat['count']
relationships = pd.DataFrame([{'scope':'all eligible trips','n':clean_rows,'pearson_r':float(np.corrcoef(arr.T)[0,1]),'covariance_min_km':float(np.cov(arr.T)[0,1])}])
group_records = []
for cat,parts in group_arrays.items():
    a=np.concatenate(parts)
    group_records.append({'propulsion':cat,'trips':len(a),'mean_duration_min':a[:,0].mean(),'median_duration_min':np.median(a[:,0]),'mean_distance_km':a[:,1].mean(),'median_distance_km':np.median(a[:,1]),'pearson_r':np.corrcoef(a.T)[0,1] if len(a)>1 else np.nan})

city_stats=daily.groupby('city_id',as_index=False).agg(trips=('trips','sum'),observed_days=('day','nunique'),first_observed=('day','min'),last_observed=('day','max'))
city_stats['active_bikes']=city_stats.city_id.map(lambda k:len(active_bikes[k]))
city_stats['trips_per_observed_day']=city_stats.trips/city_stats.observed_days
city_stats['trips_per_active_bike_period']=city_stats.trips/city_stats.active_bikes
city_stats['span_days']=(city_stats.last_observed-city_stats.first_observed).dt.days+1
city_stats['observed_day_fraction']=city_stats.observed_days/city_stats.span_days
assert city_stats.trips.sum()==clean_rows

quality=pd.DataFrame({'field':missing.index,'missing_raw':missing.values}); quality['missing_pct']=quality.missing_raw/raw_rows*100
quality.to_csv(out/'missing_values.csv',index=False)
for name, frame in [('daily_trips',daily),('hourly_trips',hours),('battery_station_coverage',battery),('descriptive_stats',stat),('relationships',relationships),('propulsion_summary',pd.DataFrame(group_records)),('city_summary',city_stats),('plot_sample',sample)]:
    frame.to_csv(out/(name+'.csv'), index=False)
meta={'raw_rows':raw_rows,'raw_columns':len(missing),'clean_rows':clean_rows,'duplicate_hash_candidates':duplicate_hash_candidates,'quality_checks':dict(checks),'date_min_local':str(daily.day.min().date()),'date_max_local':str(daily.day.max().date()),'city_ids_with_trips':int(daily.city_id.nunique()),'city_reference_count':len(cities),'bike_reference_count':len(bikes),'bike_type_reference_count':len(types),'plot_sample_rows':len(sample),'plot_sampling_fraction':0.0015,'plot_seed':42,'source_release_sha256':'2556feed26836a4e9384bf1d6f5bde3ddabe29ea2648cffd9b9da9150e73cd5c'}
(out/'inventory.json').write_text(json.dumps(meta,indent=2),encoding='utf-8')
print(json.dumps(meta,indent=2)); print(stat.to_string(index=False)); print(relationships.to_string(index=False))
