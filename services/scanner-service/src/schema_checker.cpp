#include "schema_checker.hpp"
#include <algorithm>
#include <sstream>
#include <unordered_set>

namespace dqe {

SchemaChecker::SchemaChecker() {
}

SchemaChecker::~SchemaChecker() {
}

SchemaDriftResult SchemaChecker::compareSchemas(
    const std::vector<ColumnMetadata>& expected,
    const std::vector<ColumnMetadata>& actual) {
    
    SchemaDriftResult result;
    
    // Create maps for quick lookup
    std::unordered_map<std::string, ColumnMetadata> expectedMap;
    std::unordered_map<std::string, ColumnMetadata> actualMap;
    
    for (const auto& col : expected) {
        expectedMap[col.name] = col;
    }
    
    for (const auto& col : actual) {
        actualMap[col.name] = col;
    }
    
    // Check for removed columns
    for (const auto& col : expected) {
        if (actualMap.find(col.name) == actualMap.end()) {
            result.removedColumns.push_back(col.name);
            result.driftDetected = true;
        }
    }
    
    // Check for added columns and type changes
    for (const auto& col : actual) {
        auto it = expectedMap.find(col.name);
        if (it == expectedMap.end()) {
            result.addedColumns.push_back(col.name);
            result.driftDetected = true;
        } else if (it->second.type != col.type) {
            result.typeChangedColumns.push_back(col.name);
            result.driftDetected = true;
        }
    }
    
    // Build summary
    if (result.driftDetected) {
        std::ostringstream oss;
        oss << "Schema drift detected: ";
        
        if (!result.addedColumns.empty()) {
            oss << result.addedColumns.size() << " columns added, ";
        }
        if (!result.removedColumns.empty()) {
            oss << result.removedColumns.size() << " columns removed, ";
        }
        if (!result.typeChangedColumns.empty()) {
            oss << result.typeChangedColumns.size() << " type changes";
        }
        
        result.summary = oss.str();
    } else {
        result.summary = "No schema drift detected";
    }
    
    return result;
}

std::vector<ColumnMetadata> SchemaChecker::inferSchema(
    const std::vector<std::vector<std::string>>& data,
    const std::vector<std::string>& columnNames) {
    
    std::vector<ColumnMetadata> schema;
    
    if (data.empty() || columnNames.empty()) {
        return schema;
    }
    
    size_t numColumns = std::min(data[0].size(), columnNames.size());
    
    for (size_t colIdx = 0; colIdx < numColumns; ++colIdx) {
        std::vector<std::string> columnSamples;
        
        // Collect samples from this column
        size_t sampleSize = std::min(data.size(), size_t(100));
        for (size_t rowIdx = 0; rowIdx < sampleSize; ++rowIdx) {
            if (colIdx < data[rowIdx].size()) {
                columnSamples.push_back(data[rowIdx][colIdx]);
            }
        }
        
        // Infer type from samples
        DataType inferredType = inferTypeFromSamples(columnSamples);
        
        // Check if nullable
        bool nullable = std::any_of(columnSamples.begin(), columnSamples.end(),
            [](const std::string& val) {
                return val.empty() || val == "null" || val == "NULL";
            });
        
        schema.emplace_back(columnNames[colIdx], inferredType, colIdx, nullable);
    }
    
    return schema;
}

bool SchemaChecker::isCompatible(const std::vector<ColumnMetadata>& oldSchema,
                                const std::vector<ColumnMetadata>& newSchema) {
    // Check if all old columns exist in new schema
    for (const auto& oldCol : oldSchema) {
        bool found = false;
        for (const auto& newCol : newSchema) {
            if (oldCol.name == newCol.name) {
                found = true;
                // Check type compatibility
                if (!isTypeCompatible(oldCol.type, newCol.type)) {
                    return false;
                }
                break;
            }
        }
        if (!found) {
            return false; // Column removed - not compatible
        }
    }
    
    return true;
}

void SchemaChecker::storeSchemaVersion(const std::string& datasetId,
                                      const SchemaVersion& version) {
    schemaHistory_[datasetId].push_back(version);
}

SchemaVersion SchemaChecker::getLatestSchema(const std::string& datasetId) {
    auto it = schemaHistory_.find(datasetId);
    if (it != schemaHistory_.end() && !it->second.empty()) {
        return it->second.back();
    }
    return SchemaVersion();
}

DataType SchemaChecker::inferTypeFromSamples(const std::vector<std::string>& samples) {
    if (samples.empty()) {
        return DataType::UNKNOWN;
    }
    
    // Count type occurrences
    int intCount = 0;
    int doubleCount = 0;
    int boolCount = 0;
    int stringCount = 0;
    int nullCount = 0;
    
    for (const auto& sample : samples) {
        if (sample.empty() || sample == "null" || sample == "NULL") {
            nullCount++;
            continue;
        }
        
        // Check if boolean
        std::string lower = sample;
        std::transform(lower.begin(), lower.end(), lower.begin(), ::tolower);
        if (lower == "true" || lower == "false" || lower == "yes" || lower == "no") {
            boolCount++;
            continue;
        }
        
        // Check if integer
        bool isInt = true;
        size_t start = 0;
        if (sample[0] == '-' || sample[0] == '+') start = 1;
        
        for (size_t i = start; i < sample.length(); ++i) {
            if (!std::isdigit(sample[i])) {
                isInt = false;
                break;
            }
        }
        
        if (isInt && sample.length() > start) {
            intCount++;
            continue;
        }
        
        // Check if double
        try {
            size_t pos;
            std::stod(sample, &pos);
            if (pos == sample.length()) {
                doubleCount++;
                continue;
            }
        } catch (...) {}
        
        stringCount++;
    }
    
    // Determine predominant type (excluding nulls)
    int totalNonNull = intCount + doubleCount + boolCount + stringCount;
    if (totalNonNull == 0) {
        return DataType::NULL_TYPE;
    }
    
    if (boolCount > totalNonNull * 0.8) return DataType::BOOLEAN;
    if (intCount > totalNonNull * 0.8) return DataType::INTEGER;
    if (doubleCount > totalNonNull * 0.8) return DataType::DOUBLE;
    
    return DataType::STRING;
}

bool SchemaChecker::isTypeCompatible(DataType oldType, DataType newType) {
    if (oldType == newType) return true;
    
    // Integer can be widened to Double
    if (oldType == DataType::INTEGER && newType == DataType::DOUBLE) {
        return true;
    }
    
    // Any type can be widened to String
    if (newType == DataType::STRING) {
        return true;
    }
    
    return false;
}

} // namespace dqe
