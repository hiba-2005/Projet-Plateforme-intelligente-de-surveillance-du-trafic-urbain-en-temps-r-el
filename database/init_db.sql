
CREATE TABLE traffic_realtime (
    route VARCHAR(50) PRIMARY KEY,
    timestamp TIMESTAMP,
    car_count INTEGER,
    bike_count INTEGER,
    bus_count INTEGER,
    truck_count INTEGER,
    vehicle_count INTEGER,
    avg_speed INTEGER,
    traffic_state VARCHAR(20),
    congestion BOOLEAN
);

CREATE TABLE traffic_history (
    id SERIAL PRIMARY KEY,
    route VARCHAR(50),
    timestamp TIMESTAMP,
    car_count INTEGER,
    bike_count INTEGER,
    bus_count INTEGER,
    truck_count INTEGER,
    vehicle_count INTEGER,
    avg_speed INTEGER,
    traffic_state VARCHAR(20),
    congestion BOOLEAN
);


