"""
Tools for the Fleet Operations AI Agent.
Each tool is a discrete capability the agent can choose to invoke:
  - query_fleet_database: run read-only SQL queries against the fleet DB
  - calculate_fuel_cost: estimate fuel cost for a given distance and vehicle efficiency
  - get_driver_safety_report: look up a driver's safety score and delivery history
  - get_vehicle_maintenance_status: check if a vehicle is due for maintenance

Author: Mohammed Aman
"""

import sqlite3
import os
from langchain_core.tools import tool

DB_PATH = os.path.join(os.path.dirname(__file__), "fleet.db")

# Maintenance is due every 5,000 km since last service (matches the sample
# policy document's stated maintenance schedule in the RAG project)
MAINTENANCE_INTERVAL_KM = 5000


def _get_connection():
    if not os.path.exists(DB_PATH):
        raise FileNotFoundError(
            f"Database not found at {DB_PATH}. Run 'python3 create_database.py' first."
        )
    return sqlite3.connect(DB_PATH)


@tool
def query_fleet_database(sql_query: str) -> str:
    """
    Run a READ-ONLY SQL query against the fleet database and return the results.

    The database has three tables:
    - vehicles(vehicle_id, vehicle_type, status, odometer_km, last_maintenance_date, fuel_efficiency_km_per_liter)
    - drivers(driver_id, driver_name, assigned_vehicle_id, safety_score, total_deliveries)
    - deliveries(delivery_id, vehicle_id, driver_id, delivery_date, distance_km, fuel_cost_sar, on_time, route_name)

    Only SELECT queries are allowed. Use this to answer questions about
    fleet performance, delivery history, driver stats, vehicle status, etc.

    Example: "SELECT route_name, AVG(distance_km) FROM deliveries GROUP BY route_name"
    """
    query_lower = sql_query.strip().lower()
    if not query_lower.startswith("select"):
        return "Error: Only SELECT queries are permitted for safety reasons."

    forbidden = ["drop", "delete", "update", "insert", "alter", "create"]
    if any(word in query_lower for word in forbidden):
        return "Error: Query contains a disallowed keyword. Only read-only SELECT queries are permitted."

    try:
        conn = _get_connection()
        cursor = conn.cursor()
        cursor.execute(sql_query)
        columns = [desc[0] for desc in cursor.description]
        rows = cursor.fetchall()
        conn.close()

        if not rows:
            return "Query executed successfully but returned no rows."

        result_lines = [", ".join(columns)]
        for row in rows[:25]:  # cap output to keep it manageable
            result_lines.append(", ".join(str(v) for v in row))

        output = "\n".join(result_lines)
        if len(rows) > 25:
            output += f"\n... ({len(rows) - 25} more rows not shown)"
        return output
    except sqlite3.Error as e:
        return f"SQL Error: {e}"


@tool
def calculate_fuel_cost(distance_km: float, fuel_efficiency_km_per_liter: float,
                         fuel_price_per_liter: float = 2.18) -> str:
    """
    Calculate the estimated fuel cost for a trip.

    Args:
        distance_km: distance of the trip in kilometers
        fuel_efficiency_km_per_liter: vehicle's fuel efficiency (km per liter)
        fuel_price_per_liter: current fuel price in SAR (default 2.18, approx. Saudi diesel price)

    Returns the estimated cost in Saudi Riyals (SAR).
    """
    if fuel_efficiency_km_per_liter <= 0:
        return "Error: fuel efficiency must be greater than zero."

    liters_needed = distance_km / fuel_efficiency_km_per_liter
    cost = liters_needed * fuel_price_per_liter
    return (
        f"For a {distance_km} km trip at {fuel_efficiency_km_per_liter} km/L: "
        f"{round(liters_needed, 2)} liters needed, "
        f"estimated cost = SAR {round(cost, 2)} "
        f"(at SAR {fuel_price_per_liter}/liter)"
    )


@tool
def get_vehicle_maintenance_status(vehicle_id: str) -> str:
    """
    Check whether a specific vehicle is due for maintenance, based on its
    current odometer reading and the standard 5,000 km maintenance interval.

    Args:
        vehicle_id: the vehicle ID to check, e.g. "VH-1001"
    """
    try:
        conn = _get_connection()
        cursor = conn.cursor()
        cursor.execute(
            "SELECT vehicle_type, status, odometer_km, last_maintenance_date "
            "FROM vehicles WHERE vehicle_id = ?",
            (vehicle_id,),
        )
        row = cursor.fetchone()
        conn.close()

        if not row:
            return f"No vehicle found with ID '{vehicle_id}'."

        vehicle_type, status, odometer_km, last_maintenance_date = row
        km_since_service_estimate = odometer_km % MAINTENANCE_INTERVAL_KM
        km_until_due = MAINTENANCE_INTERVAL_KM - km_since_service_estimate

        due_status = "DUE NOW" if km_until_due < 300 else f"due in ~{km_until_due} km"

        return (
            f"{vehicle_id} ({vehicle_type}, status: {status}): "
            f"odometer at {odometer_km} km, last maintenance {last_maintenance_date}. "
            f"Maintenance {due_status} (interval: every {MAINTENANCE_INTERVAL_KM} km)."
        )
    except sqlite3.Error as e:
        return f"Database error: {e}"


ALL_TOOLS = [query_fleet_database, calculate_fuel_cost, get_vehicle_maintenance_status]
