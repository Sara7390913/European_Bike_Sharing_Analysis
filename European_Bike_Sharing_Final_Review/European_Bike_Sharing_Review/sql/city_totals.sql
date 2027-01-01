SELECT c.city_id, c.name, c.country, SUM(d.trips) AS trips,
       COUNT(DISTINCT d.day) AS observed_days,
       SUM(d.trips) / COUNT(DISTINCT d.day) AS trips_per_observed_day
FROM cities c JOIN daily_trips d ON c.city_id = d.city_id
GROUP BY c.city_id, c.name, c.country
ORDER BY trips DESC;
