"""
Creates a sample SQLite fleet database for the AI Agent to query.
Simulates realistic fleet/transport data similar to what you'd see in a
SAP-integrated logistics system, for demo/portfolio purposes.

Author: Mohammed Aman
"""

import sqlite3
import random
from datetime import datetime, timedelta

DB_PATH = "fleet.db"


def create_database():
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    cursor.execute("DROP TABLE IF EXISTS vehicles")
    cursor.execute("DROP TABLE IF EXISTS deliveries")
    cursor.execute("DROP TABLE IF EXISTS drivers")

    cursor.execute("""
        CREATE TABLE vehicles (
            vehicle_id TEXT PRIMARY KEY,
            vehicle_type TEXT,
            status TEXT,
            odometer_km INTEGER,
            last_maintenance_date TEXT,
            fuel_efficiency_km_per_liter REAL
        )
    """)

    cursor.execute("""
        CREATE TABLE drivers (
            driver_id TEXT PRIMARY KEY,
            driver_name TEXT,
            assigned_vehicle_id TEXT,
            safety_score INTEGER,
            total_deliveries INTEGER
        )
    """)

    cursor.execute("""
        CREATE TABLE deliveries (
            delivery_id INTEGER PRIMARY KEY AUTOINCREMENT,
            vehicle_id TEXT,
            driver_id TEXT,
            delivery_date TEXT,
            distance_km REAL,
            fuel_cost_sar REAL,
            on_time INTEGER,
            route_name TEXT
        )
    """)

    vehicle_types = ["Refrigerated Truck", "Standard Van", "Heavy Truck", "Pickup"]
    statuses = ["Active", "Active", "Active", "Maintenance", "Active"]

    vehicles = []
    for i in range(1, 16):
        v_id = f"VH-{1000 + i}"
        vehicles.append((
            v_id,
            random.choice(vehicle_types),
            random.choice(statuses),
            random.randint(15000, 180000),
            (datetime.now() - timedelta(days=random.randint(1, 90))).strftime("%Y-%m-%d"),
            round(random.uniform(6.5, 12.0), 1),
        ))
    cursor.executemany(
        "INSERT INTO vehicles VALUES (?, ?, ?, ?, ?, ?)", vehicles
    )

    driver_names = [
        "Ahmed Al-Otaibi", "Fahad Al-Qahtani", "Mohammed Al-Harbi", "Khalid Al-Dossari",
        "Sami Al-Zahrani", "Turki Al-Ghamdi", "Nasser Al-Shehri", "Bandar Al-Mutairi",
        "Rayan Al-Amri", "Yousef Al-Malki",
    ]
    drivers = []
    for i, name in enumerate(driver_names, 1):
        d_id = f"DR-{200 + i}"
        drivers.append((
            d_id,
            name,
            vehicles[i % len(vehicles)][0],
            random.randint(65, 98),
            random.randint(50, 500),
        ))
    cursor.executemany(
        "INSERT INTO drivers VALUES (?, ?, ?, ?, ?)", drivers
    )

    routes = ["Olaya Loop", "King Fahd Express", "Al Malaz Circuit", "Diplomatic Quarter Run",
              "Al Naseem Delivery", "Granada Route", "Yasmin Zone", "Hittin Corridor"]

    deliveries = []
    base_date = datetime.now() - timedelta(days=60)
    for day in range(60):
        current_date = base_date + timedelta(days=day)
        for _ in range(random.randint(3, 8)):
            vehicle = random.choice(vehicles)
            driver = random.choice(drivers)
            distance = round(random.uniform(8, 65), 1)
            fuel_cost = round((distance / vehicle[5]) * random.uniform(2.1, 2.3), 2)
            on_time = 1 if random.random() > 0.15 else 0
            deliveries.append((
                vehicle[0],
                driver[0],
                current_date.strftime("%Y-%m-%d"),
                distance,
                fuel_cost,
                on_time,
                random.choice(routes),
            ))

    cursor.executemany(
        "INSERT INTO deliveries (vehicle_id, driver_id, delivery_date, distance_km, "
        "fuel_cost_sar, on_time, route_name) VALUES (?, ?, ?, ?, ?, ?, ?)",
        deliveries
    )

    conn.commit()
    conn.close()
    print(f"Database created: {DB_PATH}")
    print(f"  - {len(vehicles)} vehicles")
    print(f"  - {len(drivers)} drivers")
    print(f"  - {len(deliveries)} delivery records across 60 days")


if __name__ == "__main__":
    create_database()
