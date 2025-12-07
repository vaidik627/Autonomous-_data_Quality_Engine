"""
Enhanced Anomaly Detection Test Suite
Tests the improved ML service with exact row extraction and better accuracy
"""

import requests
import json
import pandas as pd

print("=" * 80)
print("ENHANCED ANOMALY DETECTION - COMPREHENSIVE TEST SUITE")
print("=" * 80)
print()

# Test 1: Multi-column dataset with exact row extraction
print("TEST 1: Multi-Column Dataset with Exact Row Extraction")
print("-" * 80)

test1_data = {
    "dataset_id": "test-multicolumn-exact",
    "data": [
        {"id": 1, "temperature": 22.5, "humidity": 45, "pressure": 1013},
        {"id": 2, "temperature": 23.1, "humidity": 47, "pressure": 1012},
        {"id": 3, "temperature": 22.8, "humidity": 46, "pressure": 1013},
        {"id": 4, "temperature": 95.0, "humidity": 48, "pressure": 1014},  # OUTLIER
        {"id": 5, "temperature": 22.9, "humidity": 45, "pressure": 1012},
        {"id": 6, "temperature": 23.2, "humidity": 5, "pressure": 1013},   # OUTLIER
        {"id": 7, "temperature": 22.7, "humidity": 46, "pressure": 1013},
        {"id": 8, "temperature": 23.0, "humidity": 47, "pressure": 950},   # OUTLIER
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
        print(f"SUCCESS - Status: 200")
        print(f"Total Records: {result['total_records']}")
        print(f"Anomalies Found: {result['anomaly_count']}")
        print(f"Anomaly Percentage: {result['anomaly_percentage']:.2f}%")
        print(f"Anomaly Indices: {result['anomaly_indices']}")
        print(f"Method Used: {result['method_used']}")
        
        if 'anomalous_rows' in result and result['anomalous_rows']:
            print(f"\nEXACT ANOMALOUS ROWS EXTRACTED:")
            for i, row in enumerate(result['anomalous_rows']):
                print(f"  Anomaly {i+1}: {row}")
            print(f"\nTEST PASSED - Exact rows extracted!")
        else:
            print(f"\nWARNING - No exact rows in response")
        
        expected_anomalies = [3, 5, 7]  # Indices of outliers
        detected_count = sum(1 for idx in expected_anomalies if idx in result['anomaly_indices'])
        print(f"\nExpected: {len(expected_anomalies)} anomalies")
        print(f"Detected: {detected_count} out of {len(expected_anomalies)}")
        
        if detected_count >= 2:
            print(f"ACCURACY: {(detected_count/len(expected_anomalies))*100:.1f}%")
    else:
        print(f"ERROR - Status: {response.status_code}")
        print(response.text)
except Exception as e:
    print(f"EXCEPTION: {str(e)}")

print("\n")

# Test 2: Sales data with extreme outliers
print("TEST 2: Sales Data - Extreme Outliers Detection")
print("-" * 80)

test2_data = {
    "dataset_id": "test-sales-outliers",
    "data": [
        {"date": "2024-01-01", "sales": 1000, "units": 50},
        {"date": "2024-01-02", "sales": 1200, "units": 60},
        {"date": "2024-01-03", "sales": 1100, "units": 55},
        {"date": "2024-01-04", "sales": 50000, "units": 2500},  # EXTREME OUTLIER
        {"date": "2024-01-05", "sales": 1150, "units": 58},
        {"date": "2024-01-06", "sales": 1050, "units": 52},
        {"date": "2024-01-07", "sales": 10, "units": 1},        # EXTREME OUTLIER
    ],
    "detection_method": "all",  # Use ensemble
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
        print(f"SUCCESS - Ensemble Method")
        print(f"Anomalies Found: {result['anomaly_count']}")
        print(f"Anomaly Indices: {result['anomaly_indices']}")
        
        if 'anomalous_rows' in result:
            print(f"\nANOMALOUS SALES RECORDS:")
            for row in result['anomalous_rows']:
                print(f"  Date: {row['date']}, Sales: ${row['sales']}, Units: {row['units']}")
        
        if 3 in result['anomaly_indices'] and 6 in result['anomaly_indices']:
            print(f"\nTEST PASSED - Both extreme outliers detected!")
        else:
            print(f"\nPARTIAL - Detected {result['anomaly_count']} anomalies")
    else:
        print(f"ERROR - Status: {response.status_code}")
except Exception as e:
    print(f"EXCEPTION: {str(e)}")

print("\n")

# Test 3: Isolation Forest Training and Detection
print("TEST 3: Isolation Forest - Auto-Training Test")
print("-" * 80)

test3_data = {
    "dataset_id": "test-isolation-forest",
    "data": [
        {"value": 10}, {"value": 12}, {"value": 11}, {"value": 13},
        {"value": 100}, {"value": 11}, {"value": 12}, {"value": 10},
        {"value": 13}, {"value": 11}
    ],
    "detection_method": "isolation_forest",
    "sensitivity": 0.15
}

try:
    response = requests.post(
        "http://localhost:8081/detect/anomalies",
        json=test3_data,
        headers={"Content-Type": "application/json"}
    )
    
    if response.status_code == 200:
        result = response.json()
        print(f"SUCCESS - Isolation Forest trained and executed")
        print(f"Anomalies Found: {result['anomaly_count']}")
        print(f"Anomaly Indices: {result['anomaly_indices']}")
        
        if 'anomalous_rows' in result:
            print(f"\nAnomalous Values:")
            for row in result['anomalous_rows']:
                print(f"  {row}")
        
        if 4 in result['anomaly_indices']:
            print(f"\nTEST PASSED - Outlier (value=100) detected!")
        else:
            print(f"\nTEST FAILED - Outlier not detected")
    else:
        print(f"ERROR - Status: {response.status_code}")
except Exception as e:
    print(f"EXCEPTION: {str(e)}")

print("\n")

# Test 4: Accuracy Comparison - Different Methods
print("TEST 4: Method Comparison - Accuracy Analysis")
print("-" * 80)

comparison_data = {
    "dataset_id": "test-comparison",
    "data": [
        {"x": 5.0, "y": 10.0},
        {"x": 5.2, "y": 10.5},
        {"x": 4.8, "y": 9.8},
        {"x": 50.0, "y": 100.0},  # OUTLIER
        {"x": 5.1, "y": 10.2},
        {"x": 4.9, "y": 9.9},
        {"x": 5.3, "y": 10.7},
        {"x": 1.0, "y": 2.0},     # OUTLIER
    ]
}

methods = ["statistical", "isolation_forest", "all"]
results_summary = []

for method in methods:
    comparison_data["detection_method"] = method
    comparison_data["sensitivity"] = 0.1
    
    try:
        response = requests.post(
            "http://localhost:8081/detect/anomalies",
            json=comparison_data,
            headers={"Content-Type": "application/json"}
        )
        
        if response.status_code == 200:
            result = response.json()
            expected = [3, 7]
            detected_count = sum(1 for idx in expected if idx in result['anomaly_indices'])
            accuracy = (detected_count / len(expected)) * 100
            
            results_summary.append({
                'method': method,
                'detected': result['anomaly_count'],
                'accuracy': accuracy,
                'indices': result['anomaly_indices']
            })
            
            print(f"\nMethod: {method.upper()}")
            print(f"  Detected: {result['anomaly_count']} anomalies")
            print(f"  Indices: {result['anomaly_indices']}")
            print(f"  Accuracy: {accuracy:.1f}%")
    except Exception as e:
        print(f"\nMethod: {method.upper()} - ERROR: {str(e)}")

print("\n")
print("ACCURACY SUMMARY:")
print("-" * 80)
for r in results_summary:
    print(f"{r['method']:20s} | Detected: {r['detected']} | Accuracy: {r['accuracy']:.1f}%")

# Determine best method
if results_summary:
    best = max(results_summary, key=lambda x: x['accuracy'])
    print(f"\nBEST METHOD: {best['method'].upper()} with {best['accuracy']:.1f}% accuracy")

print("\n")
print("=" * 80)
print("TEST SUITE COMPLETED")
print("=" * 80)
print("\nKEY IMPROVEMENTS:")
print("- Exact anomalous rows extraction")
print("- Multi-column anomaly detection")
print("- Ensemble method for better accuracy")
print("- Auto-training of Isolation Forest")
print("- Comprehensive accuracy testing")
