package com.dqe.validation.repository;

import com.dqe.validation.model.DataQualityReport;
import org.springframework.data.jpa.repository.JpaRepository;
import org.springframework.data.jpa.repository.Query;
import org.springframework.data.repository.query.Param;
import org.springframework.stereotype.Repository;

import java.time.LocalDateTime;
import java.util.List;
import java.util.Optional;

/**
 * Repository for DataQualityReport entity
 */
@Repository
public interface DataQualityReportRepository extends JpaRepository<DataQualityReport, Long> {

    List<DataQualityReport> findByDatasetIdOrderByValidationTimestampDesc(String datasetId);

    List<DataQualityReport> findByStatus(DataQualityReport.ValidationStatus status);

    List<DataQualityReport> findByValidationTimestampBetween(
            LocalDateTime start,
            LocalDateTime end);

    Optional<DataQualityReport> findTopByDatasetIdOrderByValidationTimestampDesc(String datasetId);

    @Query("SELECT r FROM DataQualityReport r WHERE r.overallHealthScore < :threshold")
    List<DataQualityReport> findReportsWithLowHealthScore(@Param("threshold") Double threshold);

    @Query("SELECT r FROM DataQualityReport r WHERE r.schemaDriftDetected = true")
    List<DataQualityReport> findReportsWithSchemaDrift();

    @Query("SELECT AVG(r.overallHealthScore) FROM DataQualityReport r WHERE r.datasetId = :datasetId")
    Double getAverageHealthScoreByDataset(@Param("datasetId") String datasetId);

    @Query("SELECT r FROM DataQualityReport r WHERE r.datasetId = :datasetId " +
            "AND r.validationTimestamp >= :since ORDER BY r.validationTimestamp DESC")
    List<DataQualityReport> findRecentReportsByDataset(
            @Param("datasetId") String datasetId,
            @Param("since") LocalDateTime since);
}
