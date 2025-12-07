package com.dqe.validation.model;

import jakarta.persistence.*;
import lombok.AllArgsConstructor;
import lombok.Builder;
import lombok.Data;
import lombok.NoArgsConstructor;

import java.time.LocalDateTime;
import java.util.Map;

/**
 * Entity representing statistical profile of a dataset
 */
@Entity
@Table(name = "dataset_profiles")
@Data
@Builder
@NoArgsConstructor
@AllArgsConstructor
public class DatasetProfile {

    @Id
    @GeneratedValue(strategy = GenerationType.IDENTITY)
    private Long id;

    @Column(nullable = false)
    private String datasetId;

    @Column(nullable = false)
    private String columnName;

    // Statistical metrics
    private String dataType;
    private Long totalCount;
    private Long nullCount;
    private Long distinctCount;
    private Double nullPercentage;
    private Double uniquenessRatio;

    // Numerical statistics
    private Double mean;
    private Double median;
    private Double stdDev;
    private Double min;
    private Double max;
    private Double q1;
    private Double q3;
    private Double skewness;
    private Double kurtosis;

    // Categorical statistics
    private String mostFrequentValue;
    private Long mostFrequentCount;
    private Integer cardinalityCount;

    // Pattern analysis
    @Column(columnDefinition = "TEXT")
    private String commonPatterns;

    // Distribution information
    @Column(columnDefinition = "jsonb")
    private Map<String, Object> distributionStats;

    // Anomaly indicators
    private Integer outlierCount;
    private Double anomalyScore;

    @Column(nullable = false)
    private LocalDateTime profiledAt;

    @Column(nullable = false, updatable = false)
    private LocalDateTime createdAt;

    @PrePersist
    protected void onCreate() {
        createdAt = LocalDateTime.now();
        if (profiledAt == null) {
            profiledAt = LocalDateTime.now();
        }
    }
}
