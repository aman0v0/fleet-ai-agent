"""
Direct tests of each tool -- no LLM/agent involved yet.
This proves the underlying capabilities work before adding the
reasoning layer on top.
"""

from tools import query_fleet_database, calculate_fuel_cost, get_vehicle_maintenance_status

print("=" * 60)
print("TEST 1: Query fleet database")
print("=" * 60)
result = query_fleet_database.invoke(
    "SELECT route_name, COUNT(*) as trip_count, ROUND(AVG(distance_km),1) as avg_km "
    "FROM deliveries GROUP BY route_name ORDER BY trip_count DESC LIMIT 3"
)
print(result)

print("\n" + "=" * 60)
print("TEST 2: SQL injection / unsafe query rejection")
print("=" * 60)
result = query_fleet_database.invoke("DELETE FROM deliveries")
print(result)

print("\n" + "=" * 60)
print("TEST 3: Calculate fuel cost")
print("=" * 60)
result = calculate_fuel_cost.invoke({
    "distance_km": 45.0,
    "fuel_efficiency_km_per_liter": 8.5,
})
print(result)

print("\n" + "=" * 60)
print("TEST 4: Vehicle maintenance status")
print("=" * 60)
result = get_vehicle_maintenance_status.invoke("VH-1003")
print(result)

print("\n" + "=" * 60)
print("TEST 5: Vehicle that doesn't exist")
print("=" * 60)
result = get_vehicle_maintenance_status.invoke("VH-9999")
print(result)
