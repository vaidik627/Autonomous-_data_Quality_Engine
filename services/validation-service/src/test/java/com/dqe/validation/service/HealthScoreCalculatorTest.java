package com.dqe.validation.service;

import com.dqe.validation.dto.ValidationResponse;
import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.Test;

import java.util.*;

import static org.junit.jupiter.api.Assertions.*;

/**
 * Unit tests for HealthScoreCalculator
 */
class HealthScoreCalculatorTest {

    private HealthScoreCalculator calculator;

    @BeforeEach
    void setUp() {
        calculator = new HealthScoreCalculator();
    }

    @Test
    void testCalculate_PerfectScore() {
        Map<String, Object> results = new HashMap<>();
        results.put("totalRecords", 100000L);
        results.put("validRecords", 100000L);
        results.put("issues", new ArrayList<>());

        ValidationResponse.DataHealthScore score = calculator.calculate(results);

        assertNotNull(score);
        assertTrue(score.getOverall() >= 95.0, "Perfect data should have >95% overall score");
        assertEquals(100.0, score.getCompleteness());
        assertEquals(100.0, score.getConsistency());
        assertEquals(100.0, score.getAccuracy());
        assertEquals(100.0, score.getUniqueness());
        assertEquals(100.0, score.getValidity());
    }

    @Test
    void testCalculate_WithNullIssues() {
        Map<String, Object> results = new HashMap<>();
        results.put("totalRecords", 100000L);
        results.put("validRecords", 98000L);

        List<ValidationResponse.ValidationIssue> issues = new ArrayList<>();
        issues.add(ValidationResponse.ValidationIssue.builder()
                .issueType("NOT_NULL")
                .affectedRecords(2000L)
                .build());

        results.put("issues", issues);

        ValidationResponse.DataHealthScore score = calculator.calculate(results);

        assertNotNull(score);
        assertEquals(98.0, score.getCompleteness(), "Completeness should be 98%");
        assertTrue(score.getOverall() < 100.0, "Overall score should be less than perfect");
    }

    @Test
    void testCalculate_WithDuplicates() {
        Map<String, Object> results = new HashMap<>();
        results.put("totalRecords", 100000L);
        results.put("validRecords", 99000L);

        List<ValidationResponse.ValidationIssue> issues = new ArrayList<>();
        issues.add(ValidationResponse.ValidationIssue.builder()
                .issueType("UNIQUE")
                .affectedRecords(1000L)
                .build());

        results.put("issues", issues);

        ValidationResponse.DataHealthScore score = calculator.calculate(results);

        assertNotNull(score);
        assertEquals(99.0, score.getUniqueness(), "Uniqueness should be 99%");
    }

    @Test
    void testCalculate_WithMultipleIssues() {
        Map<String, Object> results = new HashMap<>();
        results.put("totalRecords", 100000L);
        results.put("validRecords", 85000L);

        List<ValidationResponse.ValidationIssue> issues = new ArrayList<>();
        issues.add(ValidationResponse.ValidationIssue.builder()
                .issueType("NOT_NULL")
                .affectedRecords(5000L)
                .build());
        issues.add(ValidationResponse.ValidationIssue.builder()
                .issueType("UNIQUE")
                .affectedRecords(3000L)
                .build());
        issues.add(ValidationResponse.ValidationIssue.builder()
                .issueType("RANGE")
                .affectedRecords(7000L)
                .build());

        results.put("issues", issues);

        ValidationResponse.DataHealthScore score = calculator.calculate(results);

        assertNotNull(score);
        assertTrue(score.getOverall() >= 80.0 && score.getOverall() <= 95.0,
                "Score with moderate issues should be 80-95%");
        assertEquals(95.0, score.getCompleteness(), "Completeness: (1 - 5000/100000) * 100");
        assertEquals(97.0, score.getUniqueness(), "Uniqueness: (1 - 3000/100000) * 100");
        assertEquals(93.0, score.getAccuracy(), "Accuracy: (1 - 7000/100000) * 100");
    }

    @Test
    void testCalculate_ZeroRecords() {
        Map<String, Object> results = new HashMap<>();
        results.put("totalRecords", 0L);
        results.put("validRecords", 0L);
        results.put("issues", new ArrayList<>());

        ValidationResponse.DataHealthScore score = calculator.calculate(results);

        assertNotNull(score);
        // Should handle division by zero gracefully
        assertEquals(100.0, score.getCompleteness());
        assertEquals(100.0, score.getConsistency());
    }

    @Test
    void testCalculate_ScoreRounding() {
        Map<String, Object> results = new HashMap<>();
        results.put("totalRecords", 100000L);
        results.put("validRecords", 85555L);
        results.put("issues", new ArrayList<>());

        ValidationResponse.DataHealthScore score = calculator.calculate(results);

        assertNotNull(score);
        // Check that scores are rounded to 2 decimal places
        String overallStr = String.valueOf(score.getOverall());
        int decimalPlaces = overallStr.contains(".") ? overallStr.substring(overallStr.indexOf(".") + 1).length() : 0;
        assertTrue(decimalPlaces <= 2, "Score should be rounded to max 2 decimal places");
    }
}
