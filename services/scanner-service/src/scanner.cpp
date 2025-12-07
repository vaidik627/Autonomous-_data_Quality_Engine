#include "scanner.hpp"
#include <fstream>
#include <sstream>
#include <algorithm>
#include <cctype>
#include <regex>
#include <thread>
#include <future>

namespace dqe {

DataScanner::DataScanner() 
    : maxSampleSize_(10), parallelProcessing_(true) {
}

DataScanner::~DataScanner() {
}

ScanResult DataScanner::scanCSV(const std::string& filePath, 
                                const std::vector<ColumnMetadata>& expectedSchema) {
    ScanResult result;
    result.datasetId = filePath;
    
    auto startTime = std::chrono::high_resolution_clock::now();
    
    try {
        std::ifstream file(filePath);
        if (!file.is_open()) {
            result.errorMessage = "Failed to open file: " + filePath;
            return result;
        }
        
        std::string line;
        std::vector<std::vector<std::string>> data;
        
        // Read header
        if (std::getline(file, line)) {
            auto headers = parseCSVLine(line);
            result.totalColumns = headers.size();
            
            // Check schema drift
            if (headers.size() != expectedSchema.size()) {
                result.schemaDriftDetected = true;
            }
        }
        
        // Read data rows
        while (std::getline(file, line)) {
            auto row = parseCSVLine(line);
            if (!row.empty()) {
                data.push_back(row);
                result.totalRows++;
            }
        }
        
        file.close();
        
        // Validate columns
        if (!data.empty()) {
            size_t numColumns = std::min(data[0].size(), expectedSchema.size());
            
            for (size_t colIdx = 0; colIdx < numColumns; ++colIdx) {
                std::vector<std::string> columnData;
                columnData.reserve(data.size());
                
                for (const auto& row : data) {
                    if (colIdx < row.size()) {
                        columnData.push_back(row[colIdx]);
                    }
                }
                
                auto colResult = validateColumn(columnData, expectedSchema[colIdx]);
                result.columnResults.push_back(colResult);
            }
        }
        
    } catch (const std::exception& e) {
        result.errorMessage = std::string("Error scanning file: ") + e.what();
    }
    
    auto endTime = std::chrono::high_resolution_clock::now();
    result.scanDuration = std::chrono::duration_cast<std::chrono::milliseconds>(
        endTime - startTime);
    
    // Calculate throughput (simplified)
    if (result.scanDuration.count() > 0) {
        result.throughputMBps = (result.totalRows * result.totalColumns * 10.0) / 
                               (result.scanDuration.count() * 1024.0);
    }
    
    return result;
}

ScanResult DataScanner::scanMemory(const std::vector<std::vector<std::string>>& data,
                                   const std::vector<ColumnMetadata>& expectedSchema) {
    ScanResult result;
    result.datasetId = "in-memory-dataset";
    result.totalRows = data.size();
    
    auto startTime = std::chrono::high_resolution_clock::now();
    
    try {
        if (data.empty()) {
            result.errorMessage = "Empty dataset";
            return result;
        }
        
        result.totalColumns = data[0].size();
        
        // Check schema drift
        if (result.totalColumns != expectedSchema.size()) {
            result.schemaDriftDetected = true;
        }
        
        // Validate each column
        size_t numColumns = std::min(result.totalColumns, expectedSchema.size());
        
        for (size_t colIdx = 0; colIdx < numColumns; ++colIdx) {
            std::vector<std::string> columnData;
            columnData.reserve(data.size());
            
            for (const auto& row : data) {
                if (colIdx < row.size()) {
                    columnData.push_back(row[colIdx]);
                }
            }
            
            auto colResult = validateColumn(columnData, expectedSchema[colIdx]);
            result.columnResults.push_back(colResult);
        }
        
    } catch (const std::exception& e) {
        result.errorMessage = std::string("Error scanning memory: ") + e.what();
    }
    
    auto endTime = std::chrono::high_resolution_clock::now();
    result.scanDuration = std::chrono::duration_cast<std::chrono::milliseconds>(
        endTime - startTime);
    
    return result;
}

ColumnValidationResult DataScanner::validateColumn(
    const std::vector<std::string>& columnData,
    const ColumnMetadata& metadata) {
    
    ColumnValidationResult result;
    result.columnName = metadata.name;
    result.totalRecords = columnData.size();
    
    for (const auto& value : columnData) {
        if (isNull(value)) {
            result.nullCount++;
            if (!metadata.nullable) {
                result.invalidCount++;
                if (result.sampleInvalidValues.size() < maxSampleSize_) {
                    result.sampleInvalidValues.push_back("NULL");
                }
            }
        } else if (validateDataType(value, metadata.type)) {
            result.validCount++;
        } else {
            result.invalidCount++;
            if (result.sampleInvalidValues.size() < maxSampleSize_) {
                result.sampleInvalidValues.push_back(value);
            }
        }
    }
    
    if (result.totalRecords > 0) {
        result.validationRate = static_cast<double>(result.validCount) / 
                               result.totalRecords * 100.0;
    }
    
    return result;
}

bool DataScanner::validateDataType(const std::string& value, DataType expectedType) {
    if (isNull(value)) {
        return false;
    }
    
    switch (expectedType) {
        case DataType::INTEGER:
            return isInteger(value);
        case DataType::DOUBLE:
            return isDouble(value);
        case DataType::BOOLEAN:
            return isBoolean(value);
        case DataType::STRING:
            return true; // Any non-null value is valid string
        case DataType::TIMESTAMP:
            // Simplified timestamp validation
            return value.length() >= 8; // Basic check
        default:
            return false;
    }
}

bool DataScanner::detectSchemaDrift(const std::vector<ColumnMetadata>& expected,
                                    const std::vector<ColumnMetadata>& actual) {
    if (expected.size() != actual.size()) {
        return true;
    }
    
    for (size_t i = 0; i < expected.size(); ++i) {
        if (expected[i].name != actual[i].name || 
            expected[i].type != actual[i].type) {
            return true;
        }
    }
    
    return false;
}

std::vector<std::string> DataScanner::parseCSVLine(const std::string& line, char delimiter) {
    std::vector<std::string> result;
    std::string current;
    bool inQuotes = false;
    
    for (size_t i = 0; i < line.length(); ++i) {
        char c = line[i];
        
        if (c == '"') {
            inQuotes = !inQuotes;
        } else if (c == delimiter && !inQuotes) {
            result.push_back(current);
            current.clear();
        } else {
            current += c;
        }
    }
    
    result.push_back(current);
    return result;
}

DataType DataScanner::inferDataType(const std::string& value) {
    if (isNull(value)) return DataType::NULL_TYPE;
    if (isBoolean(value)) return DataType::BOOLEAN;
    if (isInteger(value)) return DataType::INTEGER;
    if (isDouble(value)) return DataType::DOUBLE;
    return DataType::STRING;
}

bool DataScanner::isInteger(const std::string& str) {
    if (str.empty()) return false;
    
    size_t start = 0;
    if (str[0] == '-' || str[0] == '+') {
        if (str.length() == 1) return false;
        start = 1;
    }
    
    for (size_t i = start; i < str.length(); ++i) {
        if (!std::isdigit(str[i])) return false;
    }
    
    return true;
}

bool DataScanner::isDouble(const std::string& str) {
    if (str.empty()) return false;
    
    try {
        size_t pos;
        std::stod(str, &pos);
        return pos == str.length();
    } catch (...) {
        return false;
    }
}

bool DataScanner::isBoolean(const std::string& str) {
    std::string lower = str;
    std::transform(lower.begin(), lower.end(), lower.begin(), ::tolower);
    return lower == "true" || lower == "false" || 
           lower == "1" || lower == "0" ||
           lower == "yes" || lower == "no";
}

bool DataScanner::isNull(const std::string& value) {
    if (value.empty()) return true;
    
    std::string lower = value;
    std::transform(lower.begin(), lower.end(), lower.begin(), ::tolower);
    
    return lower == "null" || lower == "na" || lower == "n/a" || 
           lower == "none" || lower == "nil" || lower == "";
}

} // namespace dqe
