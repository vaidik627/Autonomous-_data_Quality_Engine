package com.dqe.validation.controller;

import com.dqe.validation.dto.ValidationRequest;
import com.dqe.validation.dto.ValidationResponse;
import com.dqe.validation.model.DataQualityReport;
import com.dqe.validation.repository.DataQualityReportRepository;
import com.dqe.validation.service.ValidationEngine;
import com.fasterxml.jackson.databind.ObjectMapper;
import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.Test;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.boot.test.autoconfigure.web.servlet.WebMvcTest;
import org.springframework.boot.test.mock.mockito.MockBean;
import org.springframework.http.MediaType;
import org.springframework.test.web.servlet.MockMvc;

import java.time.LocalDateTime;
import java.util.*;

import static org.mockito.ArgumentMatchers.any;
import static org.mockito.Mockito.when;
import static org.springframework.test.web.servlet.request.MockMvcRequestBuilders.*;
import static org.springframework.test.web.servlet.result.MockMvcResultMatchers.*;

/**
 * Unit tests for ValidationController
 */
@WebMvcTest(ValidationController.class)
class ValidationControllerTest {

    @Autowired
    private MockMvc mockMvc;

    @Autowired
    private ObjectMapper objectMapper;

    @MockBean
    private ValidationEngine validationEngine;

    @MockBean
    private DataQualityReportRepository reportRepository;

    private ValidationRequest testRequest;
    private ValidationResponse testResponse;

    @BeforeEach
    void setUp() {
        // Setup test request
        testRequest = ValidationRequest.builder()
                .datasetId("test-dataset-001")
                .datasetName("Test Dataset")
                .dataSource("test-source")
                .format(ValidationRequest.DataFormat.CSV)
                .runAllRules(true)
                .enableMLDetection(true)
                .build();

        // Setup test response
        ValidationResponse.DataHealthScore healthScore = ValidationResponse.DataHealthScore.builder()
                .overall(85.5)
                .completeness(90.0)
                .consistency(88.0)
                .accuracy(82.0)
                .timeliness(95.0)
                .uniqueness(87.0)
                .validity(85.0)
                .build();

        ValidationResponse.ValidationSummary summary = ValidationResponse.ValidationSummary.builder()
                .totalRecords(100000L)
                .validRecords(85500L)
                .invalidRecords(14500L)
                .recordsWithWarnings(5000L)
                .rulesExecuted(6)
                .rulesPassed(4)
                .rulesFailed(2)
                .schemaDriftDetected(false)
                .build();

        testResponse = ValidationResponse.builder()
                .validationId(UUID.randomUUID().toString())
                .datasetId("test-dataset-001")
                .status(DataQualityReport.ValidationStatus.WARNING)
                .healthScore(healthScore)
                .summary(summary)
                .issues(new ArrayList<>())
                .startTime(LocalDateTime.now())
                .endTime(LocalDateTime.now())
                .processingTimeMs(1500L)
                .recommendations(Arrays.asList("Review data completeness", "Check for duplicates"))
                .build();
    }

    @Test
    void testValidateDataset_Success() throws Exception {
        when(validationEngine.validateDataset(any(ValidationRequest.class)))
                .thenReturn(testResponse);

        mockMvc.perform(post("/api/v1/validation/validate")
                .contentType(MediaType.APPLICATION_JSON)
                .content(objectMapper.writeValueAsString(testRequest)))
                .andExpect(status().isOk())
                .andExpect(jsonPath("$.datasetId").value("test-dataset-001"))
                .andExpect(jsonPath("$.status").value("WARNING"))
                .andExpect(jsonPath("$.healthScore.overall").value(85.5))
                .andExpect(jsonPath("$.summary.totalRecords").value(100000))
                .andExpect(jsonPath("$.summary.validRecords").value(85500));
    }

    @Test
    void testValidateDatasetAsync_Success() throws Exception {
        mockMvc.perform(post("/api/v1/validation/validate/async")
                .contentType(MediaType.APPLICATION_JSON)
                .content(objectMapper.writeValueAsString(testRequest)))
                .andExpect(status().isAccepted())
                .andExpect(content().string(org.hamcrest.Matchers.containsString("test-dataset-001")));
    }

    @Test
    void testGetLatestReport_Success() throws Exception {
        DataQualityReport report = DataQualityReport.builder()
                .id(1L)
                .datasetId("test-dataset-001")
                .datasetName("Test Dataset")
                .overallHealthScore(85.5)
                .status(DataQualityReport.ValidationStatus.WARNING)
                .totalRecords(100000L)
                .validRecords(85500L)
                .build();

        when(reportRepository.findTopByDatasetIdOrderByValidationTimestampDesc("test-dataset-001"))
                .thenReturn(Optional.of(report));

        mockMvc.perform(get("/api/v1/validation/reports/dataset/test-dataset-001/latest"))
                .andExpect(status().isOk())
                .andExpect(jsonPath("$.datasetId").value("test-dataset-001"))
                .andExpect(jsonPath("$.overallHealthScore").value(85.5));
    }

    @Test
    void testGetLatestReport_NotFound() throws Exception {
        when(reportRepository.findTopByDatasetIdOrderByValidationTimestampDesc("non-existent"))
                .thenReturn(Optional.empty());

        mockMvc.perform(get("/api/v1/validation/reports/dataset/non-existent/latest"))
                .andExpect(status().isNotFound());
    }

    @Test
    void testGetLowHealthReports_Success() throws Exception {
        List<DataQualityReport> reports = Arrays.asList(
                DataQualityReport.builder()
                        .id(1L)
                        .datasetId("dataset-1")
                        .overallHealthScore(65.0)
                        .build(),
                DataQualityReport.builder()
                        .id(2L)
                        .datasetId("dataset-2")
                        .overallHealthScore(55.0)
                        .build());

        when(reportRepository.findReportsWithLowHealthScore(70.0))
                .thenReturn(reports);

        mockMvc.perform(get("/api/v1/validation/reports/low-health")
                .param("threshold", "70.0"))
                .andExpect(status().isOk())
                .andExpect(jsonPath("$.length()").value(2))
                .andExpect(jsonPath("$[0].overallHealthScore").value(65.0));
    }

    @Test
    void testHealthCheck_Success() throws Exception {
        mockMvc.perform(get("/api/v1/validation/health"))
                .andExpect(status().isOk())
                .andExpect(content().string("Validation Service is running"));
    }
}
