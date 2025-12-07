#ifndef VALIDATOR_HPP
#define VALIDATOR_HPP

#include <string>
#include <vector>
#include <unordered_map>
#include <functional>
#include <regex>

namespace dqe {

/**
 * Validation rule types
 */
enum class RuleType {
    NOT_NULL,
    UNIQUE,
    RANGE,
    PATTERN,
    LENGTH,
    CUSTOM
};

/**
 * Validation rule definition
 */
struct ValidationRule {
    std::string name;
    RuleType type;
    std::string targetColumn;
    
    // Rule parameters
    std::unordered_map<std::string, std::string> parameters;
    
    // Custom validation function
    std::function<bool(const std::string&)> customValidator;
    
    ValidationRule(const std::string& n, RuleType t, const std::string& col)
        : name(n), type(t), targetColumn(col) {}
};

/**
 * Validation result
 */
struct ValidationResult {
    bool passed;
    size_t violationCount;
    std::vector<std::string> sampleViolations;
    std::string message;
    
    ValidationResult() : passed(true), violationCount(0) {}
};

/**
 * Fast column-level validator
 */
class Validator {
public:
    Validator();
    ~Validator();
    
    /**
     * Validate column data against rule
     */
    ValidationResult validate(const std::vector<std::string>& columnData,
                             const ValidationRule& rule);
    
    /**
     * Check NOT NULL constraint
     */
    ValidationResult validateNotNull(const std::vector<std::string>& data);
    
    /**
     * Check UNIQUE constraint
     */
    ValidationResult validateUnique(const std::vector<std::string>& data);
    
    /**
     * Check RANGE constraint
     */
    ValidationResult validateRange(const std::vector<std::string>& data,
                                   double minValue, double maxValue);
    
    /**
     * Check PATTERN constraint
     */
    ValidationResult validatePattern(const std::vector<std::string>& data,
                                    const std::string& pattern);
    
    /**
     * Check LENGTH constraint
     */
    ValidationResult validateLength(const std::vector<std::string>& data,
                                   size_t minLength, size_t maxLength);
    
    /**
     * Set maximum sample violations to collect
     */
    void setMaxSampleSize(size_t size) { maxSampleSize_ = size; }

private:
    size_t maxSampleSize_;
    
    /**
     * Check if value is null/empty
     */
    bool isNull(const std::string& value);
    
    /**
     * Convert string to double
     */
    bool tryParseDouble(const std::string& str, double& result);
};

} // namespace dqe

#endif // VALIDATOR_HPP
