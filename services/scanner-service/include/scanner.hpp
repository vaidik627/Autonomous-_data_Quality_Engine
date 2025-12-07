#ifndef SCANNER_HPP
#define SCANNER_HPP

#include <string>
#include <vector>
#include <memory>
#include <unordered_map>
#include <chrono>

namespace dqe {

/**
 * Data types supported by the scanner
 */
enum class DataType {
    INTEGER,
    DOUBLE,
    STRING,
    BOOLEAN,
    TIMESTAMP,
    NULL_TYPE,
    UNKNOWN
};

/**
 * Column metadata
 */
struct ColumnMetadata {
    std::string name;
    DataType type;
    size_t index;
    bool nullable;
    
    ColumnMetadata(const std::string& n, DataType t, size_t idx, bool null = true)
        : name(n), type(t), index(idx), nullable(null) {}
};

/**
 * Validation result for a single column
 */
struct ColumnValidationResult {
    std::string columnName;
    size_t totalRecords;
    size_t nullCount;
    size_t validCount;
    size_t invalidCount;
    std::vector<std::string> sampleInvalidValues;
    double validationRate;
    
    ColumnValidationResult() 
        : totalRecords(0), nullCount(0), validCount(0), 
          invalidCount(0), validationRate(0.0) {}
};

/**
 * Overall scan result
 */
struct ScanResult {
    std::string datasetId;
    size_t totalRows;
    size_t totalColumns;
    std::vector<ColumnValidationResult> columnResults;
    std::chrono::milliseconds scanDuration;
    double throughputMBps;
    bool schemaDriftDetected;
    std::string errorMessage;
    
    ScanResult() 
        : totalRows(0), totalColumns(0), scanDuration(0), 
          throughputMBps(0.0), schemaDriftDetected(false) {}
};

/**
 * High-performance data scanner
 * Optimized for fast column-level validation
 */
class DataScanner {
public:
    DataScanner();
    ~DataScanner();
    
    /**
     * Scan CSV file
     */
    ScanResult scanCSV(const std::string& filePath, 
                       const std::vector<ColumnMetadata>& expectedSchema);
    
    /**
     * Scan in-memory data
     */
    ScanResult scanMemory(const std::vector<std::vector<std::string>>& data,
                          const std::vector<ColumnMetadata>& expectedSchema);
    
    /**
     * Validate column data type
     */
    bool validateDataType(const std::string& value, DataType expectedType);
    
    /**
     * Detect schema drift
     */
    bool detectSchemaDrift(const std::vector<ColumnMetadata>& expected,
                          const std::vector<ColumnMetadata>& actual);
    
    /**
     * Set maximum sample size for invalid values
     */
    void setMaxSampleSize(size_t size) { maxSampleSize_ = size; }
    
    /**
     * Enable/disable parallel processing
     */
    void setParallelProcessing(bool enable) { parallelProcessing_ = enable; }

private:
    size_t maxSampleSize_;
    bool parallelProcessing_;
    
    /**
     * Parse CSV line
     */
    std::vector<std::string> parseCSVLine(const std::string& line, char delimiter = ',');
    
    /**
     * Infer data type from value
     */
    DataType inferDataType(const std::string& value);
    
    /**
     * Validate single column
     */
    ColumnValidationResult validateColumn(
        const std::vector<std::string>& columnData,
        const ColumnMetadata& metadata);
    
    /**
     * Check if string is integer
     */
    bool isInteger(const std::string& str);
    
    /**
     * Check if string is double
     */
    bool isDouble(const std::string& str);
    
    /**
     * Check if string is boolean
     */
    bool isBoolean(const std::string& str);
    
    /**
     * Check if value is null/empty
     */
    bool isNull(const std::string& value);
};

} // namespace dqe

#endif // SCANNER_HPP
