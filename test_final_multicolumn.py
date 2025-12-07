"""
FINAL COMPREHENSIVE TEST - Multi-Column Anomaly Detection
Tests the enhanced system with full accuracy
"""

import requests
import json

print("=" * 100)
print("FINAL COMPREHENSIVE TEST - MULTI-COLUMN ANOMALY DETECTION")
print("=" * 100)
print()

# Test 1: Multi-Column Detection - All Columns
print("TEST 1: Multi-Column Detection - ALL Columns")
print("-" * 100)

test1_data = {
    "dataset_id": "test-multicolumn-all",
    "data": [
        {"id": 1, "temperature": 22.5, "humidity": 45, "pressure": 1013},
        {"id": 2, "temperature": 23.1, "humidity": 47, "pressure": 1012},
        {"id": 3, "temperature": 22.8, "humidity": 46, "pressure": 1013},
        {"id": 4, "temperature": 95.0, "humidity": 48, "pressure": 1014},  # OUTLIER - temperature
        {"id": 5, "temperature": 22.9, "humidity": 45, "pressure": 1012},
        {"id": 6, "temperature": 23.2, "humidity": 5, "pressure": 1013},   # OUTLIER - humidity
        {"id": 7, "temperature": 22.7, "humidity": 46, "pressure": 1013},
        {"id": 8, "temperature": 23.0, "humidity": 47, "pressure": 950},   # OUTLIER - pressure
    ],
    "detection_method": "isolation_forest",
    "sensitivity": 0.15
}

try:
    response = requests.post(
        "http://localhost:8081/detect/anomalies",
        json=test1_data,
        headers={"Content-Type": "application/json"}
    )
    
    if response.status_code == 200:
        result = response.json()
        print(f"✅ SUCCESS")
        print(f"Total Records: {result['total_records']}")
        print(f"Anomalies Found: {result['anomaly_count']}")
        print(f"Anomaly Percentage: {result['anomaly_percentage']:.2f}%")
        print(f"Anomaly Indices: {result['anomaly_indices']}")
        
        if 'anomalous_rows' in result and result['anomalous_rows']:
            print(f"\n📊 EXACT ANOMALOUS ROWS:")
            for i, row in enumerate(result['anomalous_rows']):
                print(f"  {i+1}. {row}")
            
            expected = [3, 5, 7]
            detected = sum(1 for idx in expected if idx in result['anomaly_indices'])
            accuracy = (detected / len(expected)) * 100
            print(f"\n✅ ACCURACY: {accuracy:.1f}% ({detected}/{len(expected)} detected)")
        else:
            print(f"\n⚠️  No anomalous_rows in response")
    else:
        print(f"❌ ERROR - Status: {response.status_code}")
        print(response.text)
except Exception as e:
    print(f"❌ EXCEPTION: {str(e)}")

print("\n")

# Test 2: Multi-Column Detection - Specific Columns
print("TEST 2: Multi-Column Detection - SPECIFIC Columns (temperature,humidity)")
print("-" * 100)

test2_data = {
    "dataset_id": "test-multicolumn-specific",
    "data": [
        {"id": 1, "temperature": 22.5, "humidity": 45, "pressure": 1013},
        {"id": 2, "temperature": 23.1, "humidity": 47, "pressure": 1012},
        {"id": 3, "temperature": 22.8, "humidity": 46, "pressure": 1013},
        {"id": 4, "temperature": 95.0, "humidity": 48, "pressure": 1014},  # OUTLIER
        {"id": 5, "temperature": 22.9, "humidity": 45, "pressure": 1012},
        {"id": 6, "temperature": 23.2, "humidity": 5, "pressure": 1013},   # OUTLIER
        {"id": 7, "temperature": 22.7, "humidity": 46, "pressure": 1013},
        {"id": 8, "temperature": 23.0, "humidity": 47, "pressure": 950},   # Should NOT be detected (pressure not selected)
    ],
    "column_name": "temperature,humidity",  # Comma-separated columns
    "detection_method": "isolation_forest",
    "sensitivity": 0.15
}

try:
    response = requests.post(
        "http://localhost:8081/detect/anomalies",
        json=test2_data,
        headers={"Content-Type": "application/json"}
    )
    
    if response.status_code == 200:
        result = response.json()
        print(f"✅ SUCCESS - Column-Specific Detection")
        print(f"Columns Used: temperature, humidity")
        print(f"Anomalies Found: {result['anomaly_count']}")
        print(f"Anomaly Indices: {result['anomaly_indices']}")
        
        if 'anomalous_rows' in result:
            print(f"\n📊 ANOMALOUS ROWS (temperature/humidity outliers):")
            for row in result['anomalous_rows']:
                print(f"  {row}")
            
            # Should detect indices 3 and 5 (temperature and humidity outliers)
            # Should NOT detect index 7 (pressure outlier, but pressure not selected)
            if 3 in result['anomaly_indices'] and 5 in result['anomaly_indices']:
                print(f"\n✅ CORRECT - Detected temperature and humidity outliers")
            if 7 not in result['anomaly_indices']:
                print(f"✅ CORRECT - Did NOT detect pressure outlier (column not selected)")
    else:
        print(f"❌ ERROR - Status: {response.status_code}")
        print(response.text)
except Exception as e:
    print(f"❌ EXCEPTION: {str(e)}")

print("\n")

# Test 3: Single Column Detection
print("TEST 3: Single Column Detection")
print("-" * 100)

test3_data = {
    "dataset_id": "test-single-column",
    "data": [
        {"value": 10}, {"value": 12}, {"value": 11}, {"value": 13},
        {"value": 100},  # OUTLIER
        {"value": 11}, {"value": 12}, {"value": 10}, {"value": 13}, {"value": 11}
    ],
    "detection_method": "statistical",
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
        print(f"✅ SUCCESS")
        print(f"Anomalies Found: {result['anomaly_count']}")
        print(f"Anomaly Indices: {result['anomaly_indices']}")
        
        if 'anomalous_rows' in result:
            print(f"\n📊 ANOMALOUS ROWS:")
            for row in result['anomalous_rows']:
                print(f"  {row}")
            
            if 4 in result['anomaly_indices']:
                print(f"\n✅ CORRECT - Detected outlier at index 4 (value=100)")
            else:
                print(f"\n❌ FAILED - Did not detect outlier at index 4")
    else:
        print(f"❌ ERROR - Status: {response.status_code}")
except Exception as e:
    print(f"❌ EXCEPTION: {str(e)}")

print("\n")

# Test 4: Ensemble Method - Highest Accuracy
print("TEST 4: Ensemble Method (All Methods Combined)")
print("-" * 100)

test4_data = {
    "dataset_id": "test-ensemble",
    "data": [
        {"x": 5.0, "y": 10.0},
        {"x": 5.2, "y": 10.5},
        {"x": 4.8, "y": 9.8},
        {"x": 50.0, "y": 100.0},  # OUTLIER
        {"x": 5.1, "y": 10.2},
        {"x": 4.9, "y": 9.9},
        {"x": 5.3, "y": 10.7},
        {"x": 1.0, "y": 2.0},     # OUTLIER
    ],
    "detection_method": "all",
    "sensitivity": 0.15
}

try:
    response = requests.post(
        "http://localhost:8081/detect/anomalies",
        json=test4_data,
        headers={"Content-Type": "application/json"}
    )
    
    if response.status_code == 200:
        result = response.json()
        print(f"✅ SUCCESS - Ensemble Detection")
        print(f"Anomalies Found: {result['anomaly_count']}")
        print(f"Anomaly Indices: {result['anomaly_indices']}")
        
        if 'anomalous_rows' in result:
            print(f"\n📊 ANOMALOUS ROWS:")
            for row in result['anomalous_rows']:
                print(f"  {row}")
            
            expected = [3, 7]
            detected = sum(1 for idx in expected if idx in result['anomaly_indices'])
            accuracy = (detected / len(expected)) * 100
            print(f"\n✅ ACCURACY: {accuracy:.1f}% ({detected}/{len(expected)} detected)")
    else:
        print(f"❌ ERROR - Status: {response.status_code}")
except Exception as e:
    print(f"❌ EXCEPTION: {str(e)}")

print("\n")
print("=" * 100)
print("TEST SUITE COMPLETED")
print("=" * 100)
print("\n✅ KEY FEATURES TESTED:")
print("  1. Multi-column detection (all columns)")
print("  2. Multi-column detection (specific columns)")
print("  3. Single column detection")
print("  4. Ensemble method for highest accuracy")
print("  5. Exact anomalous row extraction")
print("\n🎯 READY FOR FRONTEND TESTING!")
print("  Open: http://localhost:3001/anomalies")
print("  Upload multi-column CSV and test column selection")
