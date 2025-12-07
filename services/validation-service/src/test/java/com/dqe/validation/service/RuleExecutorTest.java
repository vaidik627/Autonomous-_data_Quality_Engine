package com.dqe.validation.service;

import com.dqe.validation.dto.ValidationRequest;
import com.dqe.validation.dto.ValidationResponse;
import com.dqe.validation.model.ValidationRule;
import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.Test;

import java.util.*;

import static org.junit.jupiter.api.Assertions.*;

/**
 * Unit tests for RuleExecutor
 */
class RuleExecutorTest {

    private RuleExecutor ruleExecutor;
    private ValidationRequest testRequest;

    @BeforeEach
    void setUp() {
        ruleExecutor = new RuleExecutor();

        testRequest = ValidationRequest.builder()
                .datasetId("test-dataset")
                .maxRecords(100000)
                .build();
    }

    @Test
    void testExecuteRules_NoRules() {
        List<ValidationRule> rules = new ArrayList<>();

        Map<String, Object> results = ruleExecutor.executeRules(rules, testRequest);

        assertNotNull(results);
        assertEquals(100000L, results.get("totalRecords"));
        assertEquals(0, results.get("rulesExecuted"));
        assertEquals(0, results.get("rulesPassed"));
        assertEquals(0, results.get("rulesFailed"));
    }

    @Test
    void testExecuteRules_NotNullRule() {
        ValidationRule rule = ValidationRule.builder()
                .ruleName("test_not_null")
                .ruleType(ValidationRule.RuleType.NOT_NULL)
                .targetColumn("email")
                .severity(ValidationRule.Severity.CRITICAL)
                .build();

        Map<String, Object> results = ruleExecutor.executeRules(
                Collections.singletonList(rule), testRequest);

        assertNotNull(results);
        assertEquals(1, results.get("rulesExecuted"));

        @SuppressWarnings("unchecked")
        List<ValidationResponse.ValidationIssue> issues = (List<ValidationResponse.ValidationIssue>) results
                .get("issues");

        assertNotNull(issues);
        assertTrue(issues.size() > 0, "Should detect null values");
        assertEquals("NOT_NULL", issues.get(0).getIssueType());
        assertEquals("email", issues.get(0).getColumnName());
    }

    @Test
    void testExecuteRules_UniqueRule() {
        ValidationRule rule = ValidationRule.builder()
                .ruleName("test_unique")
                .ruleType(ValidationRule.RuleType.UNIQUE)
                .targetColumn("user_id")
                .severity(ValidationRule.Severity.CRITICAL)
                .build();

        Map<String, Object> results = ruleExecutor.executeRules(
                Collections.singletonList(rule), testRequest);

        @SuppressWarnings("unchecked")
        List<ValidationResponse.ValidationIssue> issues = (List<ValidationResponse.ValidationIssue>) results
                .get("issues");

        assertNotNull(issues);
        assertTrue(issues.size() > 0, "Should detect duplicates");
        assertEquals("UNIQUE", issues.get(0).getIssueType());
        assertNotNull(issues.get(0).getSuggestedFix());
    }

    @Test
    void testExecuteRules_RangeRule() {
        ValidationRule rule = ValidationRule.builder()
                .ruleName("test_range")
                .ruleType(ValidationRule.RuleType.RANGE)
                .targetColumn("age")
                .minThreshold(0.0)
                .maxThreshold(120.0)
                .severity(ValidationRule.Severity.HIGH)
                .build();

        Map<String, Object> results = ruleExecutor.executeRules(
                Collections.singletonList(rule), testRequest);

        @SuppressWarnings("unchecked")
        List<ValidationResponse.ValidationIssue> issues = (List<ValidationResponse.ValidationIssue>) results
                .get("issues");

        assertNotNull(issues);
        assertTrue(issues.size() > 0, "Should detect out-of-range values");
        assertEquals("RANGE", issues.get(0).getIssueType());
        assertTrue(issues.get(0).getDescription().contains("range"));
    }

    @Test
    void testExecuteRules_MultipleRules() {
        List<ValidationRule> rules = Arrays.asList(
                ValidationRule.builder()
                        .ruleName("rule1")
                        .ruleType(ValidationRule.RuleType.NOT_NULL)
                        .targetColumn("email")
                        .severity(ValidationRule.Severity.CRITICAL)
                        .build(),
                ValidationRule.builder()
                        .ruleName("rule2")
                        .ruleType(ValidationRule.RuleType.UNIQUE)
                        .targetColumn("user_id")
                        .severity(ValidationRule.Severity.CRITICAL)
                        .build(),
                ValidationRule.builder()
                        .ruleName("rule3")
                        .ruleType(ValidationRule.RuleType.RANGE)
                        .targetColumn("age")
                        .minThreshold(0.0)
                        .maxThreshold(120.0)
                        .severity(ValidationRule.Severity.HIGH)
                        .build());

        Map<String, Object> results = ruleExecutor.executeRules(rules, testRequest);

        assertEquals(3, results.get("rulesExecuted"));

        @SuppressWarnings("unchecked")
        List<ValidationResponse.ValidationIssue> issues = (List<ValidationResponse.ValidationIssue>) results
                .get("issues");

        assertTrue(issues.size() >= 3, "Should have issues from all rules");

        // Verify different issue types
        Set<String> issueTypes = new HashSet<>();
        for (ValidationResponse.ValidationIssue issue : issues) {
            issueTypes.add(issue.getIssueType());
        }
        assertTrue(issueTypes.contains("NOT_NULL"));
        assertTrue(issueTypes.contains("UNIQUE"));
        assertTrue(issueTypes.contains("RANGE"));
    }

    @Test
    void testExecuteRules_AffectedRecordsCalculation() {
        ValidationRule rule = ValidationRule.builder()
                .ruleName("test_rule")
                .ruleType(ValidationRule.RuleType.NOT_NULL)
                .targetColumn("test_column")
                .severity(ValidationRule.Severity.CRITICAL)
                .build();

        Map<String, Object> results = ruleExecutor.executeRules(
                Collections.singletonList(rule), testRequest);

        Long totalRecords = (Long) results.get("totalRecords");
        Long validRecords = (Long) results.get("validRecords");

        assertTrue(validRecords <= totalRecords,
                "Valid records should not exceed total records");
        assertTrue(validRecords >= 0,
                "Valid records should not be negative");
    }
}
