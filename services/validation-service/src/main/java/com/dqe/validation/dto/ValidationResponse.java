package com.dqe.validation.dto;

import com.dqe.validation.model.DataQualityReport;
import lombok.AllArgsConstructor;
import lombok.Builder;
import lombok.Data;
import lombok.NoArgsConstructor;

import java.time.LocalDateTime;
import java.util.List;
import java.util.Map;

/**
 * DTO for validation response
 */
@Data
@Builder
@NoArgsConstructor
@AllArgsConstructor
public class ValidationResponse {

    private String validationId;
    private String datasetId;
    private DataQualityReport.ValidationStatus status;

    // Health scores
    private DataHealthScore healthScore;

    // Validation results
    private ValidationSummary summary;
    private List<ValidationIssue> issues;

    // Processing info
    private LocalDateTime startTime;
    private LocalDateTime endTime;
    private Long processingTimeMs;

    // Recommendations
    private List<String> recommendations;

    private Map<String, Object> metadata;

    @Data
    @Builder
    @NoArgsConstructor
    @AllArgsConstructor
    public static class DataHealthScore {
        private Double overall;
        private Double completeness;
        private Double consistency;
        private Double accuracy;
        private Double timeliness;
        private Double uniqueness;
        private Double validity;
    }

    @Data
    @Builder
    @NoArgsConstructor
    @AllArgsConstructor
    public static class ValidationSummary {
        private Long totalRecords;
        private Long validRecords;
        private Long invalidRecords;
        private Long recordsWithWarnings;
        private Integer rulesExecuted;
        private Integer rulesPassed;
        private Integer rulesFailed;
        private Boolean schemaDriftDetected;
    }

    @Data
    @Builder
    @NoArgsConstructor
    @AllArgsConstructor
    public static class ValidationIssue {
        private String issueType;
        private String severity;
        private String columnName;
        private String ruleName;
        private String description;
        private Long affectedRecords;
        private List<String> sampleValues;
        private String suggestedFix;
    }
}
