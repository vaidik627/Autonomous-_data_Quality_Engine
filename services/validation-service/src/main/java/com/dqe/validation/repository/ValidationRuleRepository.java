package com.dqe.validation.repository;

import com.dqe.validation.model.ValidationRule;
import org.springframework.data.jpa.repository.JpaRepository;
import org.springframework.data.jpa.repository.Query;
import org.springframework.stereotype.Repository;

import java.util.List;
import java.util.Optional;

/**
 * Repository for ValidationRule entity
 */
@Repository
public interface ValidationRuleRepository extends JpaRepository<ValidationRule, Long> {

    Optional<ValidationRule> findByRuleName(String ruleName);

    List<ValidationRule> findByEnabledTrue();

    List<ValidationRule> findByRuleType(ValidationRule.RuleType ruleType);

    List<ValidationRule> findBySeverity(ValidationRule.Severity severity);

    List<ValidationRule> findByEnabledTrueOrderByPriorityDesc();

    @Query("SELECT r FROM ValidationRule r WHERE r.enabled = true AND r.targetColumn = :column")
    List<ValidationRule> findActiveRulesForColumn(String column);

    @Query("SELECT r FROM ValidationRule r WHERE r.enabled = true AND r.severity IN ('CRITICAL', 'HIGH')")
    List<ValidationRule> findCriticalRules();
}
