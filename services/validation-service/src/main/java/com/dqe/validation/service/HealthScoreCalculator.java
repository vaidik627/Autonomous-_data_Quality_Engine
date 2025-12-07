package com.dqe.validation.service;

import com.dqe.validation.dto.ValidationResponse;
import lombok.extern.slf4j.Slf4j;
import org.springframework.stereotype.Service;

import java.util.Map;

/**
 * Calculates comprehensive Data Health Score
 */
@Service
@Slf4j
public class HealthScoreCalculator {

    private static final double COMPLETENESS_WEIGHT = 0.20;
    private static final double CONSISTENCY_WEIGHT = 0.15;
    private static final double ACCURACY_WEIGHT = 0.25;
    private static final double TIMELINESS_WEIGHT = 0.10;
    private static final double UNIQUENESS_WEIGHT = 0.15;
    private static final double VALIDITY_WEIGHT = 0.15;

    /**
     * Calculate overall data health score
     */
    public ValidationResponse.DataHealthScore calculate(Map<String, Object> validationResults) {

        long totalRecords = (Long) validationResults.getOrDefault("totalRecords", 1L);
        long validRecords = (Long) validationResults.getOrDefault("validRecords", totalRecords);

        // Calculate individual scores
        double completeness = calculateCompleteness(validationResults, totalRecords);
        double consistency = calculateConsistency(validationResults, totalRecords);
        double accuracy = calculateAccuracy(validationResults, totalRecords);
        double timeliness = calculateTimeliness(validationResults);
        double uniqueness = calculateUniqueness(validationResults, totalRecords);
        double validity = calculateValidity(validRecords, totalRecords);

        // Calculate weighted overall score
        double overall = (completeness * COMPLETENESS_WEIGHT) +
                (consistency * CONSISTENCY_WEIGHT) +
                (accuracy * ACCURACY_WEIGHT) +
                (timeliness * TIMELINESS_WEIGHT) +
                (uniqueness * UNIQUENESS_WEIGHT) +
                (validity * VALIDITY_WEIGHT);

        log.info("Calculated health scores - Overall: {}, Completeness: {}, Accuracy: {}",
                overall, completeness, accuracy);

        return ValidationResponse.DataHealthScore.builder()
                .overall(roundScore(overall))
                .completeness(roundScore(completeness))
                .consistency(roundScore(consistency))
                .accuracy(roundScore(accuracy))
                .timeliness(roundScore(timeliness))
                .uniqueness(roundScore(uniqueness))
                .validity(roundScore(validity))
                .build();
    }

    /**
     * Calculate completeness score (no missing values)
     */
    private double calculateCompleteness(Map<String, Object> results, long totalRecords) {
        // Count null-related issues
        @SuppressWarnings("unchecked")
        java.util.List<ValidationResponse.ValidationIssue> issues = (java.util.List<ValidationResponse.ValidationIssue>) results
                .getOrDefault("issues", new java.util.ArrayList<>());

        long nullRecords = issues.stream()
                .filter(i -> "NOT_NULL".equals(i.getIssueType()))
                .mapToLong(ValidationResponse.ValidationIssue::getAffectedRecords)
                .sum();

        if (totalRecords == 0)
            return 100.0;

        double completenessRatio = 1.0 - ((double) nullRecords / totalRecords);
        return Math.max(0, completenessRatio * 100.0);
    }

    /**
     * Calculate consistency score (format and pattern consistency)
     */
    private double calculateConsistency(Map<String, Object> results, long totalRecords) {
        @SuppressWarnings("unchecked")
        java.util.List<ValidationResponse.ValidationIssue> issues = (java.util.List<ValidationResponse.ValidationIssue>) results
                .getOrDefault("issues", new java.util.ArrayList<>());

        long inconsistentRecords = issues.stream()
                .filter(i -> "PATTERN".equals(i.getIssueType()) ||
                        "FORMAT_VALIDATION".equals(i.getIssueType()))
                .mapToLong(ValidationResponse.ValidationIssue::getAffectedRecords)
                .sum();

        if (totalRecords == 0)
            return 100.0;

        double consistencyRatio = 1.0 - ((double) inconsistentRecords / totalRecords);
        return Math.max(0, consistencyRatio * 100.0);
    }

    /**
     * Calculate accuracy score (values within expected ranges)
     */
    private double calculateAccuracy(Map<String, Object> results, long totalRecords) {
        @SuppressWarnings("unchecked")
        java.util.List<ValidationResponse.ValidationIssue> issues = (java.util.List<ValidationResponse.ValidationIssue>) results
                .getOrDefault("issues", new java.util.ArrayList<>());

        long inaccurateRecords = issues.stream()
                .filter(i -> "RANGE".equals(i.getIssueType()) ||
                        "STATISTICAL".equals(i.getIssueType()))
                .mapToLong(ValidationResponse.ValidationIssue::getAffectedRecords)
                .sum();

        if (totalRecords == 0)
            return 100.0;

        double accuracyRatio = 1.0 - ((double) inaccurateRecords / totalRecords);
        return Math.max(0, accuracyRatio * 100.0);
    }

    /**
     * Calculate timeliness score (data freshness)
     */
    private double calculateTimeliness(Map<String, Object> results) {
        // In real implementation, would check data timestamps
        // For now, return high score
        return 95.0;
    }

    /**
     * Calculate uniqueness score (no duplicates)
     */
    private double calculateUniqueness(Map<String, Object> results, long totalRecords) {
        @SuppressWarnings("unchecked")
        java.util.List<ValidationResponse.ValidationIssue> issues = (java.util.List<ValidationResponse.ValidationIssue>) results
                .getOrDefault("issues", new java.util.ArrayList<>());

        long duplicateRecords = issues.stream()
                .filter(i -> "UNIQUE".equals(i.getIssueType()))
                .mapToLong(ValidationResponse.ValidationIssue::getAffectedRecords)
                .sum();

        if (totalRecords == 0)
            return 100.0;

        double uniquenessRatio = 1.0 - ((double) duplicateRecords / totalRecords);
        return Math.max(0, uniquenessRatio * 100.0);
    }

    /**
     * Calculate validity score (overall valid records ratio)
     */
    private double calculateValidity(long validRecords, long totalRecords) {
        if (totalRecords == 0)
            return 100.0;

        return ((double) validRecords / totalRecords) * 100.0;
    }

    /**
     * Round score to 2 decimal places
     */
    private double roundScore(double score) {
        return Math.round(score * 100.0) / 100.0;
    }
}
