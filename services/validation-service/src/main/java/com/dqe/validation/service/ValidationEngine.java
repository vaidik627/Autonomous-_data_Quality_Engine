package com.dqe.validation.service;

import com.dqe.validation.dto.ValidationRequest;
import com.dqe.validation.dto.ValidationResponse;
import com.dqe.validation.model.DataQualityReport;
import com.dqe.validation.model.ValidationRule;
import com.dqe.validation.repository.DataQualityReportRepository;
import com.dqe.validation.repository.ValidationRuleRepository;
import lombok.RequiredArgsConstructor;
import lombok.extern.slf4j.Slf4j;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;

import java.time.LocalDateTime;
import java.util.*;
import java.util.concurrent.CompletableFuture;

/**
 * Core validation engine that orchestrates data quality checks
 */
@Service
@Slf4j
@RequiredArgsConstructor
public class ValidationEngine {

    private final ValidationRuleRepository ruleRepository;
    private final DataQualityReportRepository reportRepository;
    private final RuleExecutor ruleExecutor;
    private final HealthScoreCalculator healthScoreCalculator;
    private final KafkaProducerService kafkaProducer;

    /**
     * Execute validation synchronously
     */
    @Transactional
    public ValidationResponse validateDataset(ValidationRequest request) {
        log.info("Starting validation for dataset: {}", request.getDatasetId());

        LocalDateTime startTime = LocalDateTime.now();
        String validationId = UUID.randomUUID().toString();

        try {
            // Get applicable rules
            List<ValidationRule> rules = getApplicableRules(request);
            log.info("Found {} applicable rules", rules.size());

            // Execute rules
            Map<String, Object> validationResults = ruleExecutor.executeRules(rules, request);

            // Calculate health score
            ValidationResponse.DataHealthScore healthScore = healthScoreCalculator.calculate(validationResults);

            // Build response
            ValidationResponse response = buildValidationResponse(
                    validationId,
                    request,
                    validationResults,
                    healthScore,
                    startTime);

            // Save report
            saveReport(request, response, healthScore);

            // Publish to Kafka
            kafkaProducer.publishValidationResult(response);

            log.info("Validation completed for dataset: {} with overall score: {}",
                    request.getDatasetId(), healthScore.getOverall());

            return response;

        } catch (Exception e) {
            log.error("Validation failed for dataset: {}", request.getDatasetId(), e);
            return buildErrorResponse(validationId, request, startTime, e);
        }
    }

    /**
     * Execute validation asynchronously
     */
    public CompletableFuture<ValidationResponse> validateDatasetAsync(ValidationRequest request) {
        return CompletableFuture.supplyAsync(() -> validateDataset(request));
    }

    /**
     * Get applicable validation rules based on request
     */
    private List<ValidationRule> getApplicableRules(ValidationRequest request) {
        if (request.getRunAllRules() != null && request.getRunAllRules()) {
            return ruleRepository.findByEnabledTrueOrderByPriorityDesc();
        }

        if (request.getRuleNames() != null && !request.getRuleNames().isEmpty()) {
            List<ValidationRule> rules = new ArrayList<>();
            for (String ruleName : request.getRuleNames()) {
                ruleRepository.findByRuleName(ruleName).ifPresent(rules::add);
            }
            return rules;
        }

        // Default: return critical rules
        return ruleRepository.findCriticalRules();
    }

    /**
     * Build validation response from results
     */
    private ValidationResponse buildValidationResponse(
            String validationId,
            ValidationRequest request,
            Map<String, Object> results,
            ValidationResponse.DataHealthScore healthScore,
            LocalDateTime startTime) {

        LocalDateTime endTime = LocalDateTime.now();
        long processingTime = java.time.Duration.between(startTime, endTime).toMillis();

        // Extract statistics from results
        Long totalRecords = (Long) results.getOrDefault("totalRecords", 0L);
        Long validRecords = (Long) results.getOrDefault("validRecords", 0L);
        Long invalidRecords = totalRecords - validRecords;

        // Build summary
        ValidationResponse.ValidationSummary summary = ValidationResponse.ValidationSummary.builder()
                .totalRecords(totalRecords)
                .validRecords(validRecords)
                .invalidRecords(invalidRecords)
                .recordsWithWarnings((Long) results.getOrDefault("warningRecords", 0L))
                .rulesExecuted((Integer) results.getOrDefault("rulesExecuted", 0))
                .rulesPassed((Integer) results.getOrDefault("rulesPassed", 0))
                .rulesFailed((Integer) results.getOrDefault("rulesFailed", 0))
                .schemaDriftDetected((Boolean) results.getOrDefault("schemaDrift", false))
                .build();

        // Extract issues
        @SuppressWarnings("unchecked")
        List<ValidationResponse.ValidationIssue> issues = (List<ValidationResponse.ValidationIssue>) results
                .getOrDefault("issues", new ArrayList<>());

        // Generate recommendations
        List<String> recommendations = generateRecommendations(healthScore, issues);

        // Determine status
        DataQualityReport.ValidationStatus status = determineStatus(healthScore.getOverall());

        return ValidationResponse.builder()
                .validationId(validationId)
                .datasetId(request.getDatasetId())
                .status(status)
                .healthScore(healthScore)
                .summary(summary)
                .issues(issues)
                .startTime(startTime)
                .endTime(endTime)
                .processingTimeMs(processingTime)
                .recommendations(recommendations)
                .metadata(results)
                .build();
    }

    /**
     * Save validation report to database
     */
    private void saveReport(
            ValidationRequest request,
            ValidationResponse response,
            ValidationResponse.DataHealthScore healthScore) {

        DataQualityReport report = DataQualityReport.builder()
                .datasetId(request.getDatasetId())
                .datasetName(request.getDatasetName())
                .validationTimestamp(response.getStartTime())
                .overallHealthScore(healthScore.getOverall())
                .completenessScore(healthScore.getCompleteness())
                .consistencyScore(healthScore.getConsistency())
                .accuracyScore(healthScore.getAccuracy())
                .timelinessScore(healthScore.getTimeliness())
                .uniquenessScore(healthScore.getUniqueness())
                .validityScore(healthScore.getValidity())
                .totalRecords(response.getSummary().getTotalRecords())
                .validRecords(response.getSummary().getValidRecords())
                .invalidRecords(response.getSummary().getInvalidRecords())
                .status(response.getStatus())
                .schemaDriftDetected(response.getSummary().getSchemaDriftDetected())
                .issuesSummary(buildIssuesSummary(response.getIssues()))
                .build();

        reportRepository.save(report);
    }

    /**
     * Generate recommendations based on validation results
     */
    private List<String> generateRecommendations(
            ValidationResponse.DataHealthScore healthScore,
            List<ValidationResponse.ValidationIssue> issues) {

        List<String> recommendations = new ArrayList<>();

        if (healthScore.getCompleteness() < 80.0) {
            recommendations.add("Consider implementing data completeness checks at ingestion");
        }
        if (healthScore.getUniqueness() < 90.0) {
            recommendations.add("Review duplicate detection logic and add unique constraints");
        }
        if (healthScore.getConsistency() < 85.0) {
            recommendations.add("Standardize data formats across all data sources");
        }

        long criticalIssues = issues.stream()
                .filter(i -> "CRITICAL".equals(i.getSeverity()))
                .count();

        if (criticalIssues > 0) {
            recommendations.add("Address " + criticalIssues + " critical issues immediately");
        }

        return recommendations;
    }

    /**
     * Determine validation status based on health score
     */
    private DataQualityReport.ValidationStatus determineStatus(Double healthScore) {
        if (healthScore >= 90.0)
            return DataQualityReport.ValidationStatus.PASSED;
        if (healthScore >= 70.0)
            return DataQualityReport.ValidationStatus.WARNING;
        return DataQualityReport.ValidationStatus.FAILED;
    }

    /**
     * Build error response
     */
    private ValidationResponse buildErrorResponse(
            String validationId,
            ValidationRequest request,
            LocalDateTime startTime,
            Exception error) {

        return ValidationResponse.builder()
                .validationId(validationId)
                .datasetId(request.getDatasetId())
                .status(DataQualityReport.ValidationStatus.ERROR)
                .startTime(startTime)
                .endTime(LocalDateTime.now())
                .metadata(Map.of("error", error.getMessage()))
                .build();
    }

    /**
     * Build issues summary text
     */
    private String buildIssuesSummary(List<ValidationResponse.ValidationIssue> issues) {
        if (issues.isEmpty())
            return "No issues detected";

        Map<String, Long> issuesByType = new HashMap<>();
        for (ValidationResponse.ValidationIssue issue : issues) {
            issuesByType.merge(issue.getIssueType(), 1L, (a, b) -> a + b);
        }

        return issuesByType.toString();
    }
}
