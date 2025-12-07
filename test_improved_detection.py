import requests
import json

print("=" * 70)
print("IMPROVED ANOMALY DETECTION TESTS")
print("Testing with Enhanced Statistical Detector")
print("=" * 70)
print()

# Test 1: Dataset with multiple subtle anomalies
print("TEST 1: Multiple Subtle Anomalies")
print("-" * 70)

test1_data = {
    "dataset_id": "test-multiple-anomalies",
    "data": [
        {"value": 10}, {"value": 12}, {"value": 11}, {"value": 13}, {"value": 9},
        {"value": 11}, {"value": 25}, {"value": 12}, {"value": 10}, {"value": 11},
        {"value": 100}, {"value": 13}, {"value": 12}, {"value": 22}, {"value": 11},
        {"value": 10}, {"value": 9}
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
        print("SUCCESS - Status: 200")
        print(f"Total Records: {result['total_records']}")
        print(f"Anomalies Found: {result['anomaly_count']}")
        print(f"Anomaly Percentage: {result['anomaly_percentage']:.2f}%")
        print(f"Anomaly Indices: {result['anomaly_indices']}")
        print(f"Method Used: {result['method_used']}")
        
        print("\nDetected Anomalous Values:")
        for idx in result['anomaly_indices']:
            print(f"  Index {idx}: value = {test1_data['data'][idx]['value']}")
        
        expected_anomalies = [6, 10, 13]
        detected_count = sum(1 for idx in expected_anomalies if idx in result['anomaly_indices'])
        
        print(f"\nExpected anomalies at indices: {expected_anomalies}")
        print(f"Detected {detected_count} out of {len(expected_anomalies)} expected anomalies")
        
        if detected_count == len(expected_anomalies):
            print("TEST PASSED - All anomalies detected!")
        elif detected_count > 0:
            print(f"PARTIAL SUCCESS - Detected {detected_count}/{len(expected_anomalies)}")
        else:
            print("TEST FAILED - No expected anomalies detected")
    else:
        print(f"ERROR - Status: {response.status_code}")
        print(response.text)
except Exception as e:
    print(f"EXCEPTION: {str(e)}")

print("\n")

# Test 2: Comparison with old vs new threshold
print("TEST 2: Sensitivity Comparison")
print("-" * 70)

test_data = {
    "dataset_id": "test-sensitivity",
    "data": [
        {"value": 10}, {"value": 12}, {"value": 11}, {"value": 13},
        {"value": 20}, {"value": 11}, {"value": 12}, {"value": 10}
    ],
    "detection_method": "statistical",
    "sensitivity": 0.1
}

try:
    response = requests.post(
        "http://localhost:8081/detect/anomalies",
        json=test_data,
        headers={"Content-Type": "application/json"}
    )
    
    if response.status_code == 200:
        result = response.json()
        print("SUCCESS - Status: 200")
        print(f"Total Records: {result['total_records']}")
        print(f"Anomalies Found: {result['anomaly_count']}")
        print(f"Anomaly Indices: {result['anomaly_indices']}")
        print(f"Method: {result['method_used']}")
        
        if result['anomaly_count'] > 0:
            print("\nDetected Values:")
            for idx in result['anomaly_indices']:
                print(f"  Index {idx}: value = {test_data['data'][idx]['value']}")
            print("TEST PASSED - Anomaly detected with improved sensitivity!")
        else:
            print("TEST FAILED - No anomalies detected")
    else:
        print(f"ERROR - Status: {response.status_code}")
except Exception as e:
    print(f"EXCEPTION: {str(e)}")

print("\n")

# Test 3: Both lower and upper outliers
print("TEST 3: Bidirectional Outliers")
print("-" * 70)

test3_data = {
    "dataset_id": "test-bidirectional",
    "data": [
        {"value": 50}, {"value": 52}, {"value": 51}, {"value": 5},
        {"value": 53}, {"value": 49}, {"value": 51}, {"value": 95},
        {"value": 50}, {"value": 52}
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
        print("SUCCESS - Status: 200")
        print(f"Anomalies Found: {result['anomaly_count']}")
        print(f"Anomaly Indices: {result['anomaly_indices']}")
        
        print("\nDetected Values:")
        for idx in result['anomaly_indices']:
            print(f"  Index {idx}: value = {test3_data['data'][idx]['value']}")
        
        expected = [3, 7]
        detected_both = all(idx in result['anomaly_indices'] for idx in expected)
        
        if detected_both:
            print("TEST PASSED - Both lower and upper outliers detected!")
        else:
            print(f"PARTIAL - Detected {result['anomaly_count']} out of 2 expected")
    else:
        print(f"ERROR - Status: {response.status_code}")
except Exception as e:
    print(f"EXCEPTION: {str(e)}")

print("\n")
print("=" * 70)
print("TESTS COMPLETED")
print("=" * 70)
print("\nIMPROVEMENTS:")
print("- Z-score threshold lowered from 3.0 to 2.5")
print("- Ensemble method combines 3 detection techniques")
print("- Better detection of subtle anomalies")
print("- Detects both upper and lower outliers")
