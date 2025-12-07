package com.dqe.validation.repository;

import com.dqe.validation.model.DatasetProfile;
import org.springframework.data.jpa.repository.JpaRepository;
import org.springframework.data.jpa.repository.Query;
import org.springframework.data.repository.query.Param;
import org.springframework.stereotype.Repository;

import java.util.List;
import java.util.Optional;

/**
 * Repository for DatasetProfile entity
 */
@Repository
public interface DatasetProfileRepository extends JpaRepository<DatasetProfile, Long> {

    List<DatasetProfile> findByDatasetId(String datasetId);

    Optional<DatasetProfile> findByDatasetIdAndColumnName(String datasetId, String columnName);

    List<DatasetProfile> findByDatasetIdOrderByProfiledAtDesc(String datasetId);

    @Query("SELECT p FROM DatasetProfile p WHERE p.datasetId = :datasetId " +
            "AND p.profiledAt = (SELECT MAX(p2.profiledAt) FROM DatasetProfile p2 " +
            "WHERE p2.datasetId = :datasetId AND p2.columnName = p.columnName)")
    List<DatasetProfile> findLatestProfilesByDataset(@Param("datasetId") String datasetId);

    @Query("SELECT p FROM DatasetProfile p WHERE p.outlierCount > :threshold")
    List<DatasetProfile> findProfilesWithHighOutliers(@Param("threshold") Integer threshold);

    @Query("SELECT p FROM DatasetProfile p WHERE p.nullPercentage > :threshold")
    List<DatasetProfile> findProfilesWithHighNullPercentage(@Param("threshold") Double threshold);
}
