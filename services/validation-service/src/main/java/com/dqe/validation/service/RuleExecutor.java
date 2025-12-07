package com.dqe.validation.service;

import com.dqe.validation.dto.ValidationRequest;
import com.dqe.validation.dto.ValidationResponse;
import com.dqe.validation.model.ValidationRule;
import lombok.RequiredArgsConstructor;
import lombok.extern.slf4j.Slf4j;
import org.springframework.stereotype.Service;

import java.util.*;

/**
 * Executes validation rules against datasets
 */
@Service
@Slf4j
@RequiredArgsConstructor
public class RuleExecutor {

    /**
     * Execute all validation rules
     */
    public Map<String, Object> executeRules(
            List<ValidationRule> rules,
            ValidationRequest request) {

        Map<String, Object> results = new HashMap<>();
        List<ValidationResponse.ValidationIssue> issues = new ArrayList<>();

        int rulesExecuted = 0;
        int rulesPassed = 0;
        int rulesFailed = 0;

        // Simulate data processing (in real implementation, this would read actual
        // data)
        long totalRecords = simulateDataLoad(request);
        long validRecords = totalRecords;
        long warningRecords = 0;

        for (ValidationRule rule : rules) {
            try {
                log.debug("Executing rule: {}", rule.getRuleName());

                RuleExecutionResult result = executeRule(rule, request, totalRecords);
                rulesExecuted++;

                if (result.isPassed()) {
                    rulesPassed++;
                } else {
                    rulesFailed++;
                    validRecords -= result.getAffectedRecords();

                    if (result.getSeverity() == ValidationRule.Severity.MEDIUM ||
                            result.getSeverity() == ValidationRule.Severity.LOW) {
                        warningRecords += result.getAffectedRecords();
                    }

                    issues.add(convertToIssue(rule, result));
                }

            } catch (Exception e) {
                log.error("Failed to execute rule: {}", rule.getRuleName(), e);
                rulesFailed++;
            }
        }

        results.put("totalRecords", totalRecords);
        results.put("validRecords", Math.max(0, validRecords));
        results.put("warningRecords", warningRecords);
        results.put("rulesExecuted", rulesExecuted);
        results.put("rulesPassed", rulesPassed);
        results.put("rulesFailed", rulesFailed);
        results.put("issues", issues);
        results.put("schemaDrift", false); // Would be detected by schema validator

        return results;
    }

    /**
     * Execute individual validation rule
     */
    private RuleExecutionResult executeRule(
            ValidationRule rule,
            ValidationRequest request,
            long totalRecords) {

        switch (rule.getRuleType()) {
            case NOT_NULL:
                return executeNotNullRule(rule, totalRecords);
            case UNIQUE:
                return executeUniqueRule(rule, totalRecords);
            case RANGE:
                return executeRangeRule(rule, totalRecords);
            case PATTERN:
                return executePatternRule(rule, totalRecords);
            case STATISTICAL:
                return executeStatisticalRule(rule, totalRecords);
            default:
                return RuleExecutionResult.passed();
        }
    }

    /**
     * Execute NOT_NULL validation
     */
    private RuleExecutionResult executeNotNullRule(ValidationRule rule, long totalRecords) {
        // Simulate: 2% null values
        long nullCount = (long) (totalRecords * 0.02);

        if (nullCount > 0) {
            return RuleExecutionResult.builder()
                    .passed(false)
                    .affectedRecords(nullCount)
                    .severity(rule.getSeverity())
                    .description("Found " + nullCount + " null values in column: " + rule.getTargetColumn())
                    .sampleValues(Arrays.asList("NULL", "NULL", "NULL"))
                    .suggestedFix("Apply default value or filter out null records")
                    .build();
        }

        return RuleExecutionResult.passed();
    }

    /**
     * Execute UNIQUE validation
     */
    private RuleExecutionResult executeUniqueRule(ValidationRule rule, long totalRecords) {
        // Simulate: 1% duplicates
        long duplicateCount = (long) (totalRecords * 0.01);

        if (duplicateCount > 0) {
            return RuleExecutionResult.builder()
                    .passed(false)
                    .affectedRecords(duplicateCount)
                    .severity(rule.getSeverity())
                    .description("Found " + duplicateCount + " duplicate values in column: " + rule.getTargetColumn())
                    .sampleValues(Arrays.asList("duplicate_1", "duplicate_2"))
                    .suggestedFix("Remove duplicates or add unique constraint")
                    .build();
        }

        return RuleExecutionResult.passed();
    }

    /**
     * Execute RANGE validation
     */
    private RuleExecutionResult executeRangeRule(ValidationRule rule, long totalRecords) {
        // Simulate: 3% out of range
        long outOfRangeCount = (long) (totalRecords * 0.03);

        if (outOfRangeCount > 0) {
            return RuleExecutionResult.builder()
                    .passed(false)
                    .affectedRecords(outOfRangeCount)
                    .severity(rule.getSeverity())
                    .description(String.format("Found %d values outside range [%s, %s]",
                            outOfRangeCount, rule.getMinThreshold(), rule.getMaxThreshold()))
                    .sampleValues(Arrays.asList("-999", "9999"))
                    .suggestedFix("Clamp values to valid range or investigate data source")
                    .build();
        }

        return RuleExecutionResult.passed();
    }

    /**
     * Execute PATTERN validation
     */
    private RuleExecutionResult executePatternRule(ValidationRule rule, long totalRecords) {
        // Simulate: 1.5% pattern mismatch
        long mismatchCount = (long) (totalRecords * 0.015);

        if (mismatchCount > 0) {
            return RuleExecutionResult.builder()
                    .passed(false)
                    .affectedRecords(mismatchCount)
                    .severity(rule.getSeverity())
                    .description("Found " + mismatchCount + " values not matching expected pattern")
                    .sampleValues(Arrays.asList("invalid_format_1", "invalid_format_2"))
                    .suggestedFix("Standardize format or update validation pattern")
                    .build();
        }

        return RuleExecutionResult.passed();
    }

    /**
     * Execute STATISTICAL validation
     */
    private RuleExecutionResult executeStatisticalRule(ValidationRule rule, long totalRecords) {
        // Simulate: 2.5% statistical outliers
        long outlierCount = (long) (totalRecords * 0.025);

        if (outlierCount > 0) {
            return RuleExecutionResult.builder()
                    .passed(false)
                    .affectedRecords(outlierCount)
                    .severity(rule.getSeverity())
                    .description("Detected " + outlierCount + " statistical outliers")
                    .sampleValues(Arrays.asList("outlier_value_1", "outlier_value_2"))
                    .suggestedFix("Review outliers for data quality issues or business exceptions")
                    .build();
        }

        return RuleExecutionResult.passed();
    }

    /**
     * Convert rule execution result to validation issue
     */
    private ValidationResponse.ValidationIssue convertToIssue(
            ValidationRule rule,
            RuleExecutionResult result) {

        return ValidationResponse.ValidationIssue.builder()
                .issueType(rule.getRuleType().name())
                .severity(result.getSeverity().name())
                .columnName(rule.getTargetColumn())
                .ruleName(rule.getRuleName())
                .description(result.getDescription())
                .affectedRecords(result.getAffectedRecords())
                .sampleValues(result.getSampleValues())
                .suggestedFix(result.getSuggestedFix())
                .build();
    }

    /**
     * Simulate data loading (in production, would read from actual source)
     */
    private long simulateDataLoad(ValidationRequest request) {
        if (request.getMaxRecords() != null) {
            return request.getMaxRecords();
        }
        // Default simulation: 100,000 records
        return 100000L;
    }

    /**
     * Internal class for rule execution results
     */
    @lombok.Data
    @lombok.Builder
    private static class RuleExecutionResult {
        private boolean passed;
        private long affectedRecords;
        private ValidationRule.Severity severity;
        private String description;
        private List<String> sampleValues;
        private String suggestedFix;

        static RuleExecutionResult passed() {
            return RuleExecutionResult.builder()
                    .passed(true)
                    .affectedRecords(0)
                    .build();
        }
    }
}
