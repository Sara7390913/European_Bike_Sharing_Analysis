CREATE DATABASE IF NOT EXISTS bike_sharing_course CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
USE bike_sharing_course;
CREATE TABLE IF NOT EXISTS cities (
  city_id INT PRIMARY KEY,
  name VARCHAR(150) NOT NULL,
  country VARCHAR(8) NOT NULL,
  timezone VARCHAR(80) NOT NULL
);
CREATE TABLE IF NOT EXISTS daily_trips (
  city_id INT NOT NULL,
  day DATE NOT NULL,
  propulsion VARCHAR(12) NOT NULL,
  trips BIGINT NOT NULL,
  duration_min_sum DOUBLE NOT NULL,
  distance_km_sum DOUBLE NOT NULL,
  PRIMARY KEY(city_id, day, propulsion),
  FOREIGN KEY(city_id) REFERENCES cities(city_id)
);
CREATE TABLE IF NOT EXISTS hourly_trips (
  hour TINYINT NOT NULL,
  propulsion VARCHAR(12) NOT NULL,
  trips BIGINT NOT NULL,
  PRIMARY KEY(hour, propulsion)
);
