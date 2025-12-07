package com.dqe.validation.dto;

import lombok.AllArgsConstructor;
import lombok.Builder;
import lombok.Data;
import lombok.NoArgsConstructor;

import java.util.List;
import java.util.Map;

/**
 * DTO for validation request
 */
@Data
@Builder
@NoArgsConstructor
@AllArgsConstructor
public class ValidationRequest {

    private String datasetId;
    private String datasetName;
    private String dataSource;
    private DataFormat format;

    // Data location
    private String dataLocation; // S3 path, database table, etc.

    // Schema information
    private Map<String, String> schema; // column_name -> data_type

    // Validation configuration
    private List<String> ruleNames; // Specific rules to apply
    private Boolean runAllRules;
    private Boolean enableMLDetection;
    private Boolean enableSchemaValidation;

    // Processing options
    private Integer batchSize;
    private Integer maxRecords;
    private Boolean asyncProcessing;

    // Metadata
    private Map<String, Object> metadata;

    public enum DataFormat {
        CSV,
        JSON,
        PARQUET,
        AVRO,
        DATABASE_TABLE,
        STREAM
    }
}
