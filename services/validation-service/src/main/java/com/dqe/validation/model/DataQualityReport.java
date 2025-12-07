package com.dqe.validation.model;

import jakarta.persistence.*;
import lombok.AllArgsConstructor;
import lombok.Builder;
import lombok.Data;
import lombok.NoArgsConstructor;

import java.time.LocalDateTime;
import java.util.Map;

/**
 * Entity representing a data quality validation report
 */
@Entity
@Table(name = "data_quality_reports")
@Data
@Builder
@NoArgsConstructor
@AllArgsConstructor
public class DataQualityReport {

    @Id
    @GeneratedValue(strategy = GenerationType.IDENTITY)
    private Long id;

    @Column(nullable = false)
    private String datasetId;

    @Column(nullable = false)
    private String datasetName;

    @Column(nullable = false)
    private LocalDateTime validationTimestamp;

    // Data Health Score (0-100)
    @Column(nullable = false)
    private Double overallHealthScore;

    // Individual metric scores
    private Double completenessScore;
    private Double consistencyScore;
    private Double accuracyScore;
    private Double timelinessScore;
    private Double uniquenessScore;
    private Double validityScore;

    // Statistics
    private Long totalRecords;
    private Long validRecords;
    private Long invalidRecords;
    private Long missingValues;
    private Long duplicateRecords;
    private Long outliers;

    // Validation status
    @Enumerated(EnumType.STRING)
    private ValidationStatus status;

    // Schema information
    private String schemaVersion;
    private Boolean schemaDriftDetected;

    // Issues detected
    @Column(columnDefinition = "TEXT")
    private String issuesSummary;

    // Metadata as JSON
    @Column(columnDefinition = "jsonb")
    private Map<String, Object> metadata;

    @Column(nullable = false, updatable = false)
    private LocalDateTime createdAt;

    @PrePersist
    protected void onCreate() {
        createdAt = LocalDateTime.now();
        if (validationTimestamp == null) {
            validationTimestamp = LocalDateTime.now();
        }
    }

    public enum ValidationStatus {
        PASSED,
        FAILED,
        WARNING,
        IN_PROGRESS,
        ERROR
    }
}
