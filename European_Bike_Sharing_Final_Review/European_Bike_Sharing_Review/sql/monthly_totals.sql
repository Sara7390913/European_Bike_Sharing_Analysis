SELECT YEAR(day) AS year, MONTH(day) AS month, SUM(trips) AS trips
FROM daily_trips GROUP BY YEAR(day), MONTH(day)
ORDER BY year, month;
