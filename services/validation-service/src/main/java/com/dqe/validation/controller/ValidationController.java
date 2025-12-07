package com.dqe.validation.controller;

import com.dqe.validation.dto.ValidationRequest;
import com.dqe.validation.dto.ValidationResponse;
import com.dqe.validation.model.DataQualityReport;
import com.dqe.validation.repository.DataQualityReportRepository;
import com.dqe.validation.service.ValidationEngine;
import io.micrometer.core.annotation.Timed;
import lombok.RequiredArgsConstructor;
import lombok.extern.slf4j.Slf4j;
import org.springframework.format.annotation.DateTimeFormat;
import org.springframework.http.HttpStatus;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.*;

import jakarta.validation.Valid;
import java.time.LocalDateTime;
import java.util.List;

/**
 * REST API controller for data validation operations
 */
@RestController
@RequestMapping("/api/v1/validation")
@Slf4j
@RequiredArgsConstructor
public class ValidationController {

    private final ValidationEngine validationEngine;
    private final DataQualityReportRepository reportRepository;

    /**
     * Validate dataset synchronously
     */
    @PostMapping("/validate")
    @Timed(value = "validation.sync", description = "Time taken for synchronous validation")
    public ResponseEntity<ValidationResponse> validateDataset(
            @Valid @RequestBody ValidationRequest request) {

        log.info("Received validation request for dataset: {}", request.getDatasetId());

        ValidationResponse response = validationEngine.validateDataset(request);

        return ResponseEntity.ok(response);
    }

    /**
     * Validate dataset asynchronously
     */
    @PostMapping("/validate/async")
    @Timed(value = "validation.async", description = "Time taken to initiate async validation")
    public ResponseEntity<String> validateDatasetAsync(
            @Valid @RequestBody ValidationRequest request) {

        log.info("Received async validation request for dataset: {}", request.getDatasetId());

        validationEngine.validateDatasetAsync(request);

        return ResponseEntity.accepted()
                .body("Validation started for dataset: " + request.getDatasetId());
    }

    /**
     * Get validation report by ID
     */
    @GetMapping("/reports/{reportId}")
    public ResponseEntity<DataQualityReport> getReport(@PathVariable Long reportId) {
        return reportRepository.findById(reportId)
                .map(ResponseEntity::ok)
                .orElse(ResponseEntity.notFound().build());
    }

    /**
     * Get all reports for a dataset
     */
    @GetMapping("/reports/dataset/{datasetId}")
    public ResponseEntity<List<DataQualityReport>> getReportsByDataset(
            @PathVariable String datasetId) {

        List<DataQualityReport> reports = reportRepository.findByDatasetIdOrderByValidationTimestampDesc(datasetId);

        return ResponseEntity.ok(reports);
    }

    /**
     * Get latest report for a dataset
     */
    @GetMapping("/reports/dataset/{datasetId}/latest")
    public ResponseEntity<DataQualityReport> getLatestReport(@PathVariable String datasetId) {
        return reportRepository.findTopByDatasetIdOrderByValidationTimestampDesc(datasetId)
                .map(ResponseEntity::ok)
                .orElse(ResponseEntity.notFound().build());
    }

    /**
     * Get reports within time range
     */
    @GetMapping("/reports/range")
    public ResponseEntity<List<DataQualityReport>> getReportsByTimeRange(
            @RequestParam @DateTimeFormat(iso = DateTimeFormat.ISO.DATE_TIME) LocalDateTime start,
            @RequestParam @DateTimeFormat(iso = DateTimeFormat.ISO.DATE_TIME) LocalDateTime end) {

        List<DataQualityReport> reports = reportRepository.findByValidationTimestampBetween(start, end);

        return ResponseEntity.ok(reports);
    }

    /**
     * Get reports with low health scores
     */
    @GetMapping("/reports/low-health")
    public ResponseEntity<List<DataQualityReport>> getLowHealthReports(
            @RequestParam(defaultValue = "70.0") Double threshold) {

        List<DataQualityReport> reports = reportRepository.findReportsWithLowHealthScore(threshold);

        return ResponseEntity.ok(reports);
    }

    /**
     * Get reports with schema drift
     */
    @GetMapping("/reports/schema-drift")
    public ResponseEntity<List<DataQualityReport>> getReportsWithSchemaDrift() {
        List<DataQualityReport> reports = reportRepository.findReportsWithSchemaDrift();
        return ResponseEntity.ok(reports);
    }

    /**
     * Get average health score for dataset
     */
    @GetMapping("/metrics/dataset/{datasetId}/avg-health-score")
    public ResponseEntity<Double> getAverageHealthScore(@PathVariable String datasetId) {
        Double avgScore = reportRepository.getAverageHealthScoreByDataset(datasetId);
        return ResponseEntity.ok(avgScore != null ? avgScore : 0.0);
    }

    /**
     * Health check endpoint
     */
    @GetMapping("/health")
    public ResponseEntity<String> health() {
        return ResponseEntity.ok("Validation Service is running");
    }

    /**
     * Exception handler
     */
    @ExceptionHandler(Exception.class)
    public ResponseEntity<String> handleException(Exception e) {
        log.error("Error processing request", e);
        return ResponseEntity.status(HttpStatus.INTERNAL_SERVER_ERROR)
                .body("Error: " + e.getMessage());
    }
}
