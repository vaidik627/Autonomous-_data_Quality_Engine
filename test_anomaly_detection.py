import requests
import json

# Test 1: Simple anomaly detection
print("=" * 60)
print("TEST 1: Simple Dataset with One Outlier")
print("=" * 60)

test1_data = {
    "dataset_id": "test-simple",
    "data": [
        {"value": 10},
        {"value": 12},
        {"value": 11},
        {"value": 13},
        {"value": 9},
        {"value": 11},
        {"value": 12},
        {"value": 10},
        {"value": 11},
        {"value": 100},  # Outlier
        {"value": 13},
        {"value": 12},
        {"value": 11},
        {"value": 10},
        {"value": 9}
    ],
    "detection_method": "statistical",
    "sensitivity": 0.1
}

try:
    response = requests.post(
        "http://localhost:8081/detect/anomalies",
        json=test1_data,
        headers={"Content-Type": "application/json"}
    )
    
    if response.status_code == 200:
        result = response.json()
        print(f"✅ Status: SUCCESS")
        print(f"Dataset ID: {result['dataset_id']}")
        print(f"Total Records: {result['total_records']}")
        print(f"Anomalies Found: {result['anomaly_count']}")
        print(f"Anomaly Percentage: {result['anomaly_percentage']:.2f}%")
        print(f"Anomaly Indices: {result['anomaly_indices']}")
        print(f"Anomaly Scores: {[f'{s:.2f}' for s in result['anomaly_scores']]}")
        print(f"Method Used: {result['method_used']}")
        print(f"Timestamp: {result['timestamp']}")
        print(f"\n✅ Expected: Index 9 (value=100) detected as anomaly")
        print(f"✅ Actual: {result['anomaly_indices']}")
        print(f"✅ TEST PASSED!" if 9 in result['anomaly_indices'] else "❌ TEST FAILED!")
    else:
        print(f"❌ Error: {response.status_code}")
        print(response.text)
except Exception as e:
    print(f"❌ Exception: {str(e)}")

print("\n")

# Test 2: Multi-column dataset
print("=" * 60)
print("TEST 2: Multi-Column Dataset with Temperature Anomaly")
print("=" * 60)

test2_data = {
    "dataset_id": "test-multicolumn",
    "data": [
        {"temperature": 22.5, "humidity": 65, "pressure": 1013},
        {"temperature": 23.1, "humidity": 67, "pressure": 1012},
        {"temperature": 21.8, "humidity": 64, "pressure": 1014},
        {"temperature": 22.9, "humidity": 66, "pressure": 1013},
        {"temperature": 150.0, "humidity": 68, "pressure": 1015},  # Outlier
        {"temperature": 23.5, "humidity": 65, "pressure": 1012},
        {"temperature": 22.2, "humidity": 67, "pressure": 1013},
        {"temperature": 21.9, "humidity": 64, "pressure": 1014},
        {"temperature": 23.0, "humidity": 66, "pressure": 1013},
        {"temperature": 22.7, "humidity": 65, "pressure": 1012}
    ],
    "column_name": "temperature",
    "detection_method": "statistical",
    "sensitivity": 0.1
}

try:
    response = requests.post(
        "http://localhost:8081/detect/anomalies",
        json=test2_data,
        headers={"Content-Type": "application/json"}
    )
    
    if response.status_code == 200:
        result = response.json()
        print(f"✅ Status: SUCCESS")
        print(f"Dataset ID: {result['dataset_id']}")
        print(f"Total Records: {result['total_records']}")
        print(f"Anomalies Found: {result['anomaly_count']}")
        print(f"Anomaly Percentage: {result['anomaly_percentage']:.2f}%")
        print(f"Anomaly Indices: {result['anomaly_indices']}")
        print(f"Method Used: {result['method_used']}")
        print(f"\n✅ Expected: Index 4 (temperature=150.0) detected as anomaly")
        print(f"✅ Actual: {result['anomaly_indices']}")
        print(f"✅ TEST PASSED!" if 4 in result['anomaly_indices'] else "❌ TEST FAILED!")
    else:
        print(f"❌ Error: {response.status_code}")
        print(response.text)
except Exception as e:
    print(f"❌ Exception: {str(e)}")

print("\n")

# Test 3: Isolation Forest method
print("=" * 60)
print("TEST 3: Isolation Forest Detection Method")
print("=" * 60)

test3_data = {
    "dataset_id": "test-isolation-forest",
    "data": [
        {"sales": 1000},
        {"sales": 1050},
        {"sales": 980},
        {"sales": 1020},
        {"sales": 1100},
        {"sales": 950},
        {"sales": 1030},
        {"sales": 5000},  # Outlier
        {"sales": 1010},
        {"sales": 990},
        {"sales": 1040},
        {"sales": 1020},
        {"sales": 980},
        {"sales": 1060}
    ],
    "column_name": "sales",
    "detection_method": "isolation_forest",
    "sensitivity": 0.1
}

try:
    response = requests.post(
        "http://localhost:8081/detect/anomalies",
        json=test3_data,
        headers={"Content-Type": "application/json"}
    )
    
    if response.status_code == 200:
        result = response.json()
        print(f"✅ Status: SUCCESS")
        print(f"Dataset ID: {result['dataset_id']}")
        print(f"Total Records: {result['total_records']}")
        print(f"Anomalies Found: {result['anomaly_count']}")
        print(f"Anomaly Percentage: {result['anomaly_percentage']:.2f}%")
        print(f"Anomaly Indices: {result['anomaly_indices']}")
        print(f"Method Used: {result['method_used']}")
        print(f"\n✅ Expected: Index 7 (sales=5000) detected as anomaly")
        print(f"✅ Actual: {result['anomaly_indices']}")
        print(f"✅ TEST PASSED!" if 7 in result['anomaly_indices'] else "❌ TEST FAILED!")
    else:
        print(f"❌ Error: {response.status_code}")
        print(response.text)
except Exception as e:
    print(f"❌ Exception: {str(e)}")

print("\n")

# Test 4: Ensemble method
print("=" * 60)
print("TEST 4: Ensemble (All Methods) Detection")
print("=" * 60)

test4_data = {
    "dataset_id": "test-ensemble",
    "data": [
        {"value": 10},
        {"value": 12},
        {"value": 11},
        {"value": 100},  # Outlier
        {"value": 13}
    ],
    "detection_method": "all",
    "sensitivity": 0.1
}

try:
    response = requests.post(
        "http://localhost:8081/detect/anomalies",
        json=test4_data,
        headers={"Content-Type": "application/json"}
    )
    
    if response.status_code == 200:
        result = response.json()
        print(f"✅ Status: SUCCESS")
        print(f"Dataset ID: {result['dataset_id']}")
        print(f"Total Records: {result['total_records']}")
        print(f"Anomalies Found: {result['anomaly_count']}")
        print(f"Anomaly Percentage: {result['anomaly_percentage']:.2f}%")
        print(f"Anomaly Indices: {result['anomaly_indices']}")
        print(f"Method Used: {result['method_used']}")
        print(f"\n✅ Expected: Index 3 (value=100) detected as anomaly")
        print(f"✅ Actual: {result['anomaly_indices']}")
        print(f"✅ TEST PASSED!" if 3 in result['anomaly_indices'] else "❌ TEST FAILED!")
    else:
        print(f"❌ Error: {response.status_code}")
        print(response.text)
except Exception as e:
    print(f"❌ Exception: {str(e)}")

print("\n")
print("=" * 60)
print("ALL TESTS COMPLETED")
print("=" * 60)
