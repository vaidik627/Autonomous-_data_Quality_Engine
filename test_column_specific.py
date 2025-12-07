"""
TEST: Verify Column-Specific Detection
This test ensures that when you specify a column, it ONLY detects on that column
"""

import requests
import json

print("=" * 100)
print("COLUMN-SPECIFIC DETECTION TEST")
print("=" * 100)
print()

# Test Data: Has outliers in DIFFERENT columns
test_data = [
    {"id": 1, "temperature": 22.5, "humidity": 45, "pressure": 1013},
    {"id": 2, "temperature": 23.1, "humidity": 47, "pressure": 1012},
    {"id": 3, "temperature": 22.8, "humidity": 46, "pressure": 1013},
    {"id": 4, "temperature": 95.0, "humidity": 48, "pressure": 1014},  # OUTLIER in temperature ONLY
    {"id": 5, "temperature": 22.9, "humidity": 45, "pressure": 1012},
    {"id": 6, "temperature": 23.2, "humidity": 5, "pressure": 1013},   # OUTLIER in humidity ONLY
    {"id": 7, "temperature": 22.7, "humidity": 46, "pressure": 1013},
    {"id": 8, "temperature": 23.0, "humidity": 47, "pressure": 950},   # OUTLIER in pressure ONLY
]

print("Dataset has 3 outliers in DIFFERENT columns:")
print("  - Row 3 (id=4): temperature = 95.0 (outlier)")
print("  - Row 5 (id=6): humidity = 5 (outlier)")
print("  - Row 7 (id=8): pressure = 950 (outlier)")
print()

# Test 1: Detect ONLY on temperature column
print("TEST 1: Detect ONLY on 'temperature' column")
print("-" * 100)

request1 = {
    "dataset_id": "test-temperature-only",
    "data": test_data,
    "column_name": "temperature",  # ONLY temperature
    "detection_method": "isolation_forest",
    "sensitivity": 0.15
}

try:
    response = requests.post(
        "http://localhost:8081/detect/anomalies",
        json=request1,
        headers={"Content-Type": "application/json"}
    )
    
    if response.status_code == 200:
        result = response.json()
        print(f"✅ SUCCESS")
        print(f"Anomalies Found: {result['anomaly_count']}")
        print(f"Anomaly Indices: {result['anomaly_indices']}")
        
        if 'anomalous_rows' in result:
            print(f"\nAnomalous Rows:")
            for row in result['anomalous_rows']:
                print(f"  {row}")
        
        # Should ONLY detect index 3 (temperature outlier)
        # Should NOT detect indices 5 or 7 (humidity/pressure outliers)
        if 3 in result['anomaly_indices']:
            print(f"\n✅ CORRECT - Detected temperature outlier at index 3")
        else:
            print(f"\n❌ FAILED - Did not detect temperature outlier")
        
        if 5 not in result['anomaly_indices'] and 7 not in result['anomaly_indices']:
            print(f"✅ CORRECT - Did NOT detect humidity/pressure outliers (not in selected column)")
        else:
            print(f"❌ FAILED - Incorrectly detected outliers from other columns")
            print(f"   Detected indices: {result['anomaly_indices']}")
    else:
        print(f"❌ ERROR - Status: {response.status_code}")
        print(response.text)
except Exception as e:
    print(f"❌ EXCEPTION: {str(e)}")

print("\n")

# Test 2: Detect ONLY on humidity column
print("TEST 2: Detect ONLY on 'humidity' column")
print("-" * 100)

request2 = {
    "dataset_id": "test-humidity-only",
    "data": test_data,
    "column_name": "humidity",  # ONLY humidity
    "detection_method": "isolation_forest",
    "sensitivity": 0.15
}

try:
    response = requests.post(
        "http://localhost:8081/detect/anomalies",
        json=request2,
        headers={"Content-Type": "application/json"}
    )
    
    if response.status_code == 200:
        result = response.json()
        print(f"✅ SUCCESS")
        print(f"Anomalies Found: {result['anomaly_count']}")
        print(f"Anomaly Indices: {result['anomaly_indices']}")
        
        if 'anomalous_rows' in result:
            print(f"\nAnomalous Rows:")
            for row in result['anomalous_rows']:
                print(f"  {row}")
        
        # Should ONLY detect index 5 (humidity outlier)
        if 5 in result['anomaly_indices']:
            print(f"\n✅ CORRECT - Detected humidity outlier at index 5")
        else:
            print(f"\n❌ FAILED - Did not detect humidity outlier")
        
        if 3 not in result['anomaly_indices'] and 7 not in result['anomaly_indices']:
            print(f"✅ CORRECT - Did NOT detect temperature/pressure outliers")
        else:
            print(f"❌ FAILED - Incorrectly detected outliers from other columns")
    else:
        print(f"❌ ERROR - Status: {response.status_code}")
except Exception as e:
    print(f"❌ EXCEPTION: {str(e)}")

print("\n")

# Test 3: Detect on temperature AND humidity (comma-separated)
print("TEST 3: Detect on 'temperature,humidity' (comma-separated)")
print("-" * 100)

request3 = {
    "dataset_id": "test-temp-humidity",
    "data": test_data,
    "column_name": "temperature,humidity",  # Both columns
    "detection_method": "isolation_forest",
    "sensitivity": 0.15
}

try:
    response = requests.post(
        "http://localhost:8081/detect/anomalies",
        json=request3,
        headers={"Content-Type": "application/json"}
    )
    
    if response.status_code == 200:
        result = response.json()
        print(f"✅ SUCCESS")
        print(f"Anomalies Found: {result['anomaly_count']}")
        print(f"Anomaly Indices: {result['anomaly_indices']}")
        
        if 'anomalous_rows' in result:
            print(f"\nAnomalous Rows:")
            for row in result['anomalous_rows']:
                print(f"  {row}")
        
        # Should detect indices 3 and 5 (temperature and humidity outliers)
        # Should NOT detect index 7 (pressure outlier)
        if 3 in result['anomaly_indices'] and 5 in result['anomaly_indices']:
            print(f"\n✅ CORRECT - Detected both temperature and humidity outliers")
        else:
            print(f"\n❌ FAILED - Did not detect all outliers in selected columns")
        
        if 7 not in result['anomaly_indices']:
            print(f"✅ CORRECT - Did NOT detect pressure outlier (not in selected columns)")
        else:
            print(f"❌ FAILED - Incorrectly detected pressure outlier")
    else:
        print(f"❌ ERROR - Status: {response.status_code}")
except Exception as e:
    print(f"❌ EXCEPTION: {str(e)}")

print("\n")
print("=" * 100)
print("TEST COMPLETED")
print("=" * 100)
print("\n✅ If all tests passed, column-specific detection is working correctly!")
print("   - Detects ONLY on specified column(s)")
print("   - Ignores outliers in other columns")
print("   - Supports comma-separated multi-column selection")
