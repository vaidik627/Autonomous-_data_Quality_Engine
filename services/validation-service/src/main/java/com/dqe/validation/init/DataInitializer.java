package com.dqe.validation.init;

import com.dqe.validation.model.ValidationRule;
import com.dqe.validation.repository.ValidationRuleRepository;
import lombok.RequiredArgsConstructor;
import lombok.extern.slf4j.Slf4j;
import org.springframework.boot.CommandLineRunner;
import org.springframework.stereotype.Component;

import java.util.HashMap;
import java.util.Map;

/**
 * Initialize default validation rules on startup
 */
@Component
@Slf4j
@RequiredArgsConstructor
public class DataInitializer implements CommandLineRunner {

    private final ValidationRuleRepository ruleRepository;

    @Override
    public void run(String... args) {
        if (ruleRepository.count() == 0) {
            log.info("Initializing default validation rules...");
            createDefaultRules();
            log.info("Default validation rules created successfully");
        }
    }

    private void createDefaultRules() {
        // Rule 1: Email NOT NULL
        ValidationRule emailNotNull = ValidationRule.builder()
                .ruleName("email_not_null")
                .description("Email field must not be null")
                .ruleType(ValidationRule.RuleType.NOT_NULL)
                .targetColumn("email")
                .severity(ValidationRule.Severity.CRITICAL)
                .enabled(true)
                .priority(10)
                .build();
        ruleRepository.save(emailNotNull);

        // Rule 2: User ID Unique
        ValidationRule userIdUnique = ValidationRule.builder()
                .ruleName("user_id_unique")
                .description("User ID must be unique")
                .ruleType(ValidationRule.RuleType.UNIQUE)
                .targetColumn("user_id")
                .severity(ValidationRule.Severity.CRITICAL)
                .enabled(true)
                .priority(10)
                .build();
        ruleRepository.save(userIdUnique);

        // Rule 3: Age Range
        ValidationRule ageRange = ValidationRule.builder()
                .ruleName("age_range_check")
                .description("Age must be between 0 and 120")
                .ruleType(ValidationRule.RuleType.RANGE)
                .targetColumn("age")
                .minThreshold(0.0)
                .maxThreshold(120.0)
                .severity(ValidationRule.Severity.HIGH)
                .enabled(true)
                .priority(8)
                .build();
        ruleRepository.save(ageRange);

        // Rule 4: Email Pattern
        Map<String, Object> emailConfig = new HashMap<>();
        emailConfig.put("pattern", "^[A-Za-z0-9+_.-]+@(.+)$");

        ValidationRule emailPattern = ValidationRule.builder()
                .ruleName("email_pattern_validation")
                .description("Email must match valid email pattern")
                .ruleType(ValidationRule.RuleType.PATTERN)
                .targetColumn("email")
                .ruleConfig(emailConfig)
                .severity(ValidationRule.Severity.HIGH)
                .enabled(true)
                .priority(7)
                .build();
        ruleRepository.save(emailPattern);

        // Rule 5: Statistical Outlier Detection
        ValidationRule statisticalOutlier = ValidationRule.builder()
                .ruleName("statistical_outlier_detection")
                .description("Detect statistical outliers in numerical columns")
                .ruleType(ValidationRule.RuleType.STATISTICAL)
                .targetColumn("transaction_amount")
                .warningThreshold(3.0) // 3 standard deviations
                .severity(ValidationRule.Severity.MEDIUM)
                .enabled(true)
                .priority(5)
                .build();
        ruleRepository.save(statisticalOutlier);

        // Rule 6: Phone Number Format
        Map<String, Object> phoneConfig = new HashMap<>();
        phoneConfig.put("pattern", "^\\+?[1-9]\\d{1,14}$");

        ValidationRule phonePattern = ValidationRule.builder()
                .ruleName("phone_format_validation")
                .description("Phone number must match E.164 format")
                .ruleType(ValidationRule.RuleType.PATTERN)
                .targetColumn("phone_number")
                .ruleConfig(phoneConfig)
                .severity(ValidationRule.Severity.MEDIUM)
                .enabled(true)
                .priority(6)
                .build();
        ruleRepository.save(phonePattern);

        log.info("Created 6 default validation rules");
    }
}
