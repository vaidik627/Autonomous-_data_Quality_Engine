#ifndef SCHEMA_CHECKER_HPP
#define SCHEMA_CHECKER_HPP

#include "scanner.hpp"
#include <string>
#include <vector>
#include <unordered_map>

namespace dqe {

/**
 * Schema drift detection result
 */
struct SchemaDriftResult {
    bool driftDetected;
    std::vector<std::string> addedColumns;
    std::vector<std::string> removedColumns;
    std::vector<std::string> typeChangedColumns;
    std::string summary;
    
    SchemaDriftResult() : driftDetected(false) {}
};

/**
 * Schema version information
 */
struct SchemaVersion {
    std::string version;
    std::vector<ColumnMetadata> schema;
    std::string timestamp;
    
    SchemaVersion() = default;
    SchemaVersion(const std::string& v, const std::vector<ColumnMetadata>& s)
        : version(v), schema(s) {}
};

/**
 * Schema checker for drift detection
 */
class SchemaChecker {
public:
    SchemaChecker();
    ~SchemaChecker();
    
    /**
     * Compare two schemas and detect drift
     */
    SchemaDriftResult compareSchemas(const std::vector<ColumnMetadata>& expected,
                                    const std::vector<ColumnMetadata>& actual);
    
    /**
     * Infer schema from data
     */
    std::vector<ColumnMetadata> inferSchema(
        const std::vector<std::vector<std::string>>& data,
        const std::vector<std::string>& columnNames);
    
    /**
     * Validate schema compatibility
     */
    bool isCompatible(const std::vector<ColumnMetadata>& oldSchema,
                     const std::vector<ColumnMetadata>& newSchema);
    
    /**
     * Store schema version
     */
    void storeSchemaVersion(const std::string& datasetId, 
                           const SchemaVersion& version);
    
    /**
     * Get latest schema version
     */
    SchemaVersion getLatestSchema(const std::string& datasetId);

private:
    std::unordered_map<std::string, std::vector<SchemaVersion>> schemaHistory_;
    
    /**
     * Infer data type from sample values
     */
    DataType inferTypeFromSamples(const std::vector<std::string>& samples);
    
    /**
     * Check if type change is compatible
     */
    bool isTypeCompatible(DataType oldType, DataType newType);
};

} // namespace dqe

#endif // SCHEMA_CHECKER_HPP
