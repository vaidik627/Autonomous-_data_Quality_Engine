#include "http_server.hpp"
#include "scanner.hpp"
#include "validator.hpp"
#include "schema_checker.hpp"
#include <iostream>
#include <csignal>
#include <memory>

using namespace dqe;

// Global server instance for signal handling
std::unique_ptr<HttpServer> g_server;

void signalHandler(int signal) {
    std::cout << "\nReceived signal " << signal << ", shutting down..." << std::endl;
    if (g_server) {
        g_server->stop();
    }
    exit(0);
}

void printBanner() {
    std::cout << R"(
╔══════════════════════════════════════════════════════════════╗
║                                                              ║
║   Data Quality Engine - High-Performance Scanner Service    ║
║                                                              ║
║   Version: 1.0.0                                            ║
║   Language: C++20                                           ║
║   Purpose: Ultra-fast data parsing and validation          ║
║                                                              ║
╚══════════════════════════════════════════════════════════════╝
)" << std::endl;
}

void runDemo() {
    std::cout << "\n=== Running Scanner Service Demo ===\n" << std::endl;
    
    // Demo 1: Data Scanning
    std::cout << "1. Testing Data Scanner..." << std::endl;
    DataScanner scanner;
    
    std::vector<ColumnMetadata> schema = {
        ColumnMetadata("user_id", DataType::INTEGER, 0, false),
        ColumnMetadata("username", DataType::STRING, 1, false),
        ColumnMetadata("email", DataType::STRING, 2, true),
        ColumnMetadata("age", DataType::INTEGER, 3, true),
        ColumnMetadata("active", DataType::BOOLEAN, 4, false)
    };
    
    std::vector<std::vector<std::string>> testData = {
        {"1", "john_doe", "john@example.com", "30", "true"},
        {"2", "jane_smith", "jane@example.com", "25", "true"},
        {"3", "bob_wilson", "", "35", "false"},
        {"4", "alice_brown", "alice@example.com", "invalid_age", "true"},
        {"5", "charlie_davis", "charlie@example.com", "28", "true"}
    };
    
    ScanResult scanResult = scanner.scanMemory(testData, schema);
    
    std::cout << "   ✓ Scanned " << scanResult.totalRows << " rows, " 
              << scanResult.totalColumns << " columns" << std::endl;
    std::cout << "   ✓ Scan duration: " << scanResult.scanDuration.count() << "ms" << std::endl;
    std::cout << "   ✓ Schema drift: " << (scanResult.schemaDriftDetected ? "YES" : "NO") << std::endl;
    
    for (const auto& colResult : scanResult.columnResults) {
        std::cout << "   ✓ Column '" << colResult.columnName << "': "
                  << colResult.validCount << " valid, "
                  << colResult.invalidCount << " invalid, "
                  << colResult.nullCount << " null ("
                  << std::fixed << std::setprecision(1) << colResult.validationRate << "% valid)"
                  << std::endl;
    }
    
    // Demo 2: Validation
    std::cout << "\n2. Testing Validator..." << std::endl;
    Validator validator;
    
    std::vector<std::string> emailData = {
        "john@example.com",
        "jane@example.com",
        "invalid-email",
        "bob@test.com",
        ""
    };
    
    ValidationRule emailPattern("email_pattern", RuleType::PATTERN, "email");
    emailPattern.parameters["pattern"] = R"(^[A-Za-z0-9+_.-]+@(.+)$)";
    
    ValidationResult validationResult = validator.validate(emailData, emailPattern);
    
    std::cout << "   ✓ Email validation: " << (validationResult.passed ? "PASSED" : "FAILED") << std::endl;
    std::cout << "   ✓ Violations: " << validationResult.violationCount << std::endl;
    if (!validationResult.sampleViolations.empty()) {
        std::cout << "   ✓ Sample invalid values: ";
        for (size_t i = 0; i < std::min(size_t(3), validationResult.sampleViolations.size()); ++i) {
            std::cout << "'" << validationResult.sampleViolations[i] << "' ";
        }
        std::cout << std::endl;
    }
    
    // Demo 3: Schema Drift Detection
    std::cout << "\n3. Testing Schema Drift Detection..." << std::endl;
    SchemaChecker schemaChecker;
    
    std::vector<ColumnMetadata> oldSchema = {
        ColumnMetadata("id", DataType::INTEGER, 0),
        ColumnMetadata("name", DataType::STRING, 1),
        ColumnMetadata("email", DataType::STRING, 2)
    };
    
    std::vector<ColumnMetadata> newSchema = {
        ColumnMetadata("id", DataType::INTEGER, 0),
        ColumnMetadata("name", DataType::STRING, 1),
        ColumnMetadata("email", DataType::STRING, 2),
        ColumnMetadata("phone", DataType::STRING, 3),
        ColumnMetadata("address", DataType::STRING, 4)
    };
    
    SchemaDriftResult driftResult = schemaChecker.compareSchemas(oldSchema, newSchema);
    
    std::cout << "   ✓ Drift detected: " << (driftResult.driftDetected ? "YES" : "NO") << std::endl;
    std::cout << "   ✓ Summary: " << driftResult.summary << std::endl;
    if (!driftResult.addedColumns.empty()) {
        std::cout << "   ✓ Added columns: ";
        for (const auto& col : driftResult.addedColumns) {
            std::cout << col << " ";
        }
        std::cout << std::endl;
    }
    
    std::cout << "\n=== Demo Complete ===\n" << std::endl;
}

int main(int argc, char* argv[]) {
    printBanner();
    
    // Register signal handlers
    std::signal(SIGINT, signalHandler);
    std::signal(SIGTERM, signalHandler);
    
    // Parse command line arguments
    int port = 8082; // Default port
    bool runDemoMode = false;
    
    for (int i = 1; i < argc; ++i) {
        std::string arg = argv[i];
        if (arg == "--port" && i + 1 < argc) {
            port = std::stoi(argv[++i]);
        } else if (arg == "--demo") {
            runDemoMode = true;
        } else if (arg == "--help") {
            std::cout << "Usage: " << argv[0] << " [options]\n";
            std::cout << "Options:\n";
            std::cout << "  --port PORT    Set HTTP server port (default: 8082)\n";
            std::cout << "  --demo         Run demonstration mode\n";
            std::cout << "  --help         Show this help message\n";
            return 0;
        }
    }
    
    if (runDemoMode) {
        runDemo();
        return 0;
    }
    
    // Start HTTP server
    try {
        g_server = std::make_unique<HttpServer>(port);
        
        std::cout << "\nStarting scanner service...\n" << std::endl;
        std::cout << "Configuration:" << std::endl;
        std::cout << "  Port: " << port << std::endl;
        std::cout << "  Parallel Processing: Enabled" << std::endl;
        std::cout << "  Max Sample Size: 10" << std::endl;
        std::cout << "\nPress Ctrl+C to stop the server\n" << std::endl;
        
        g_server->start();
        
    } catch (const std::exception& e) {
        std::cerr << "Error: " << e.what() << std::endl;
        return 1;
    }
    
    return 0;
}
