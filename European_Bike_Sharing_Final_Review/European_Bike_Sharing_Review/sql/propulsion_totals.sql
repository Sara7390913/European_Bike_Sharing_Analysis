SELECT propulsion, SUM(trips) AS trips,
       SUM(duration_min_sum)/SUM(trips) AS mean_duration_min,
       SUM(distance_km_sum)/SUM(trips) AS mean_distance_km
FROM daily_trips GROUP BY propulsion ORDER BY propulsion;
