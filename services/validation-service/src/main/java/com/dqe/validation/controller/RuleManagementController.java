package com.dqe.validation.controller;

import com.dqe.validation.model.ValidationRule;
import com.dqe.validation.repository.ValidationRuleRepository;
import lombok.RequiredArgsConstructor;
import lombok.extern.slf4j.Slf4j;
import org.springframework.http.HttpStatus;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.*;

import jakarta.validation.Valid;
import java.util.List;

/**
 * REST API controller for managing validation rules
 */
@RestController
@RequestMapping("/api/v1/rules")
@Slf4j
@RequiredArgsConstructor
public class RuleManagementController {

    private final ValidationRuleRepository ruleRepository;

    /**
     * Get all validation rules
     */
    @GetMapping
    public ResponseEntity<List<ValidationRule>> getAllRules() {
        List<ValidationRule> rules = ruleRepository.findAll();
        return ResponseEntity.ok(rules);
    }

    /**
     * Get rule by ID
     */
    @GetMapping("/{id}")
    public ResponseEntity<ValidationRule> getRuleById(@PathVariable Long id) {
        return ruleRepository.findById(id)
                .map(ResponseEntity::ok)
                .orElse(ResponseEntity.notFound().build());
    }

    /**
     * Get rule by name
     */
    @GetMapping("/name/{ruleName}")
    public ResponseEntity<ValidationRule> getRuleByName(@PathVariable String ruleName) {
        return ruleRepository.findByRuleName(ruleName)
                .map(ResponseEntity::ok)
                .orElse(ResponseEntity.notFound().build());
    }

    /**
     * Get all enabled rules
     */
    @GetMapping("/enabled")
    public ResponseEntity<List<ValidationRule>> getEnabledRules() {
        List<ValidationRule> rules = ruleRepository.findByEnabledTrueOrderByPriorityDesc();
        return ResponseEntity.ok(rules);
    }

    /**
     * Get rules by type
     */
    @GetMapping("/type/{ruleType}")
    public ResponseEntity<List<ValidationRule>> getRulesByType(
            @PathVariable ValidationRule.RuleType ruleType) {
        List<ValidationRule> rules = ruleRepository.findByRuleType(ruleType);
        return ResponseEntity.ok(rules);
    }

    /**
     * Get critical rules
     */
    @GetMapping("/critical")
    public ResponseEntity<List<ValidationRule>> getCriticalRules() {
        List<ValidationRule> rules = ruleRepository.findCriticalRules();
        return ResponseEntity.ok(rules);
    }

    /**
     * Create new validation rule
     */
    @PostMapping
    public ResponseEntity<ValidationRule> createRule(@Valid @RequestBody ValidationRule rule) {
        log.info("Creating new validation rule: {}", rule.getRuleName());
        ValidationRule savedRule = ruleRepository.save(rule);
        return ResponseEntity.status(HttpStatus.CREATED).body(savedRule);
    }

    /**
     * Update existing rule
     */
    @PutMapping("/{id}")
    public ResponseEntity<ValidationRule> updateRule(
            @PathVariable Long id,
            @Valid @RequestBody ValidationRule rule) {

        return ruleRepository.findById(id)
                .map(existingRule -> {
                    rule.setId(id);
                    ValidationRule updatedRule = ruleRepository.save(rule);
                    log.info("Updated validation rule: {}", updatedRule.getRuleName());
                    return ResponseEntity.ok(updatedRule);
                })
                .orElse(ResponseEntity.notFound().build());
    }

    /**
     * Enable/disable rule
     */
    @PatchMapping("/{id}/toggle")
    public ResponseEntity<ValidationRule> toggleRule(@PathVariable Long id) {
        return ruleRepository.findById(id)
                .map(rule -> {
                    rule.setEnabled(!rule.getEnabled());
                    ValidationRule updatedRule = ruleRepository.save(rule);
                    log.info("Toggled rule {} to: {}", rule.getRuleName(), rule.getEnabled());
                    return ResponseEntity.ok(updatedRule);
                })
                .orElse(ResponseEntity.notFound().build());
    }

    /**
     * Delete rule
     */
    @DeleteMapping("/{id}")
    public ResponseEntity<Void> deleteRule(@PathVariable Long id) {
        return ruleRepository.findById(id)
                .map(rule -> {
                    ruleRepository.delete(rule);
                    log.info("Deleted validation rule: {}", rule.getRuleName());
                    return ResponseEntity.noContent().<Void>build();
                })
                .orElse(ResponseEntity.notFound().build());
    }
}
