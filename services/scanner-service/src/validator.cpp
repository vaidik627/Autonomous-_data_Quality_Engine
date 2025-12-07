#include "validator.hpp"
#include <unordered_set>
#include <algorithm>
#include <sstream>

namespace dqe {

Validator::Validator() : maxSampleSize_(10) {
}

Validator::~Validator() {
}

ValidationResult Validator::validate(const std::vector<std::string>& columnData,
                                    const ValidationRule& rule) {
    switch (rule.type) {
        case RuleType::NOT_NULL:
            return validateNotNull(columnData);
            
        case RuleType::UNIQUE:
            return validateUnique(columnData);
            
        case RuleType::RANGE: {
            double minVal = std::stod(rule.parameters.at("min"));
            double maxVal = std::stod(rule.parameters.at("max"));
            return validateRange(columnData, minVal, maxVal);
        }
        
        case RuleType::PATTERN:
            return validatePattern(columnData, rule.parameters.at("pattern"));
            
        case RuleType::LENGTH: {
            size_t minLen = std::stoul(rule.parameters.at("min"));
            size_t maxLen = std::stoul(rule.parameters.at("max"));
            return validateLength(columnData, minLen, maxLen);
        }
        
        case RuleType::CUSTOM:
            if (rule.customValidator) {
                ValidationResult result;
                for (const auto& value : columnData) {
                    if (!rule.customValidator(value)) {
                        result.passed = false;
                        result.violationCount++;
                        if (result.sampleViolations.size() < maxSampleSize_) {
                            result.sampleViolations.push_back(value);
                        }
                    }
                }
                return result;
            }
            break;
    }
    
    ValidationResult result;
    result.message = "Unknown rule type";
    return result;
}

ValidationResult Validator::validateNotNull(const std::vector<std::string>& data) {
    ValidationResult result;
    
    for (const auto& value : data) {
        if (isNull(value)) {
            result.passed = false;
            result.violationCount++;
            if (result.sampleViolations.size() < maxSampleSize_) {
                result.sampleViolations.push_back("NULL");
            }
        }
    }
    
    if (!result.passed) {
        result.message = "Found " + std::to_string(result.violationCount) + " null values";
    }
    
    return result;
}

ValidationResult Validator::validateUnique(const std::vector<std::string>& data) {
    ValidationResult result;
    std::unordered_set<std::string> seen;
    std::unordered_set<std::string> duplicates;
    
    for (const auto& value : data) {
        if (!isNull(value)) {
            if (seen.count(value)) {
                duplicates.insert(value);
                result.passed = false;
                result.violationCount++;
            } else {
                seen.insert(value);
            }
        }
    }
    
    // Collect sample duplicates
    for (const auto& dup : duplicates) {
        if (result.sampleViolations.size() < maxSampleSize_) {
            result.sampleViolations.push_back(dup);
        } else {
            break;
        }
    }
    
    if (!result.passed) {
        result.message = "Found " + std::to_string(result.violationCount) + " duplicate values";
    }
    
    return result;
}

ValidationResult Validator::validateRange(const std::vector<std::string>& data,
                                         double minValue, double maxValue) {
    ValidationResult result;
    
    for (const auto& value : data) {
        if (!isNull(value)) {
            double numValue;
            if (tryParseDouble(value, numValue)) {
                if (numValue < minValue || numValue > maxValue) {
                    result.passed = false;
                    result.violationCount++;
                    if (result.sampleViolations.size() < maxSampleSize_) {
                        result.sampleViolations.push_back(value);
                    }
                }
            } else {
                // Not a number - violation
                result.passed = false;
                result.violationCount++;
                if (result.sampleViolations.size() < maxSampleSize_) {
                    result.sampleViolations.push_back(value + " (not a number)");
                }
            }
        }
    }
    
    if (!result.passed) {
        std::ostringstream oss;
        oss << "Found " << result.violationCount 
            << " values outside range [" << minValue << ", " << maxValue << "]";
        result.message = oss.str();
    }
    
    return result;
}

ValidationResult Validator::validatePattern(const std::vector<std::string>& data,
                                           const std::string& pattern) {
    ValidationResult result;
    
    try {
        std::regex regexPattern(pattern);
        
        for (const auto& value : data) {
            if (!isNull(value)) {
                if (!std::regex_match(value, regexPattern)) {
                    result.passed = false;
                    result.violationCount++;
                    if (result.sampleViolations.size() < maxSampleSize_) {
                        result.sampleViolations.push_back(value);
                    }
                }
            }
        }
        
        if (!result.passed) {
            result.message = "Found " + std::to_string(result.violationCount) + 
                           " values not matching pattern";
        }
        
    } catch (const std::regex_error& e) {
        result.passed = false;
        result.message = std::string("Invalid regex pattern: ") + e.what();
    }
    
    return result;
}

ValidationResult Validator::validateLength(const std::vector<std::string>& data,
                                          size_t minLength, size_t maxLength) {
    ValidationResult result;
    
    for (const auto& value : data) {
        if (!isNull(value)) {
            size_t len = value.length();
            if (len < minLength || len > maxLength) {
                result.passed = false;
                result.violationCount++;
                if (result.sampleViolations.size() < maxSampleSize_) {
                    result.sampleViolations.push_back(value + " (length: " + 
                                                     std::to_string(len) + ")");
                }
            }
        }
    }
    
    if (!result.passed) {
        std::ostringstream oss;
        oss << "Found " << result.violationCount 
            << " values with length outside [" << minLength << ", " << maxLength << "]";
        result.message = oss.str();
    }
    
    return result;
}

bool Validator::isNull(const std::string& value) {
    if (value.empty()) return true;
    
    std::string lower = value;
    std::transform(lower.begin(), lower.end(), lower.begin(), ::tolower);
    
    return lower == "null" || lower == "na" || lower == "n/a" || 
           lower == "none" || lower == "nil";
}

bool Validator::tryParseDouble(const std::string& str, double& result) {
    try {
        size_t pos;
        result = std::stod(str, &pos);
        return pos == str.length();
    } catch (...) {
        return false;
    }
}

} // namespace dqe
