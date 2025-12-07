#include "http_server.hpp"
#include <iostream>
#include <sstream>
#include <thread>

namespace dqe {

HttpServer::HttpServer(int port) 
    : port_(port), running_(false) {
    
    // Register default routes
    registerRoute("GET", "/health", 
        [this](const HttpRequest& req) { return handleHealthCheck(req); });
    
    registerRoute("POST", "/scan", 
        [this](const HttpRequest& req) { return handleScanRequest(req); });
    
    registerRoute("POST", "/validate", 
        [this](const HttpRequest& req) { return handleValidateRequest(req); });
    
    registerRoute("POST", "/schema/check", 
        [this](const HttpRequest& req) { return handleSchemaCheck(req); });
    
    registerRoute("GET", "/metrics", 
        [this](const HttpRequest& req) { return handleMetrics(req); });
}

HttpServer::~HttpServer() {
    stop();
}

void HttpServer::start() {
    running_ = true;
    std::cout << "Scanner Service HTTP Server started on port " << port_ << std::endl;
    std::cout << "Available endpoints:" << std::endl;
    std::cout << "  GET  /health - Health check" << std::endl;
    std::cout << "  POST /scan - Scan dataset" << std::endl;
    std::cout << "  POST /validate - Validate data" << std::endl;
    std::cout << "  POST /schema/check - Check schema drift" << std::endl;
    std::cout << "  GET  /metrics - Prometheus metrics" << std::endl;
    
    // In a real implementation, this would use a proper HTTP library
    // For now, we'll simulate the server running
    while (running_) {
        std::this_thread::sleep_for(std::chrono::seconds(1));
    }
}

void HttpServer::stop() {
    running_ = false;
    std::cout << "Scanner Service HTTP Server stopped" << std::endl;
}

void HttpServer::registerRoute(const std::string& method, 
                               const std::string& path,
                               std::function<HttpResponse(const HttpRequest&)> handler) {
    std::string key = method + " " + path;
    routes_[key] = handler;
}

HttpResponse HttpServer::handleRequest(const HttpRequest& request) {
    std::string key = request.method + " " + request.path;
    
    auto it = routes_.find(key);
    if (it != routes_.end()) {
        return it->second(request);
    }
    
    HttpResponse response;
    response.statusCode = 404;
    response.body = R"({"error": "Not found"})";
    return response;
}

HttpResponse HttpServer::handleHealthCheck(const HttpRequest& request) {
    HttpResponse response;
    response.body = R"({
        "status": "healthy",
        "service": "scanner-service",
        "version": "1.0.0",
        "timestamp": ")" + std::to_string(std::time(nullptr)) + R"("
    })";
    return response;
}

HttpResponse HttpServer::handleScanRequest(const HttpRequest& request) {
    HttpResponse response;
    
    try {
        // In real implementation, parse JSON request body
        // For now, create a sample scan result
        
        std::vector<ColumnMetadata> schema = {
            ColumnMetadata("id", DataType::INTEGER, 0, false),
            ColumnMetadata("name", DataType::STRING, 1, false),
            ColumnMetadata("email", DataType::STRING, 2, true),
            ColumnMetadata("age", DataType::INTEGER, 3, true)
        };
        
        // Simulate scanning
        std::vector<std::vector<std::string>> sampleData = {
            {"1", "John Doe", "john@example.com", "30"},
            {"2", "Jane Smith", "jane@example.com", "25"},
            {"3", "Bob Johnson", "", "35"}
        };
        
        ScanResult result = scanner_.scanMemory(sampleData, schema);
        response.body = toJson(result);
        
    } catch (const std::exception& e) {
        response.statusCode = 500;
        response.body = R"({"error": ")" + std::string(e.what()) + R"("})";
    }
    
    return response;
}

HttpResponse HttpServer::handleValidateRequest(const HttpRequest& request) {
    HttpResponse response;
    
    try {
        // Sample validation
        std::vector<std::string> sampleData = {"1", "2", "3", "", "5"};
        ValidationResult result = validator_.validateNotNull(sampleData);
        response.body = toJson(result);
        
    } catch (const std::exception& e) {
        response.statusCode = 500;
        response.body = R"({"error": ")" + std::string(e.what()) + R"("})";
    }
    
    return response;
}

HttpResponse HttpServer::handleSchemaCheck(const HttpRequest& request) {
    HttpResponse response;
    
    try {
        std::vector<ColumnMetadata> expected = {
            ColumnMetadata("id", DataType::INTEGER, 0),
            ColumnMetadata("name", DataType::STRING, 1)
        };
        
        std::vector<ColumnMetadata> actual = {
            ColumnMetadata("id", DataType::INTEGER, 0),
            ColumnMetadata("name", DataType::STRING, 1),
            ColumnMetadata("email", DataType::STRING, 2)
        };
        
        SchemaDriftResult result = schemaChecker_.compareSchemas(expected, actual);
        response.body = toJson(result);
        
    } catch (const std::exception& e) {
        response.statusCode = 500;
        response.body = R"({"error": ")" + std::string(e.what()) + R"("})";
    }
    
    return response;
}

HttpResponse HttpServer::handleMetrics(const HttpRequest& request) {
    HttpResponse response;
    response.headers["Content-Type"] = "text/plain";
    
    // Prometheus format metrics
    std::ostringstream oss;
    oss << "# HELP scanner_requests_total Total number of scan requests\n";
    oss << "# TYPE scanner_requests_total counter\n";
    oss << "scanner_requests_total 0\n\n";
    
    oss << "# HELP scanner_scan_duration_seconds Time spent scanning\n";
    oss << "# TYPE scanner_scan_duration_seconds histogram\n";
    oss << "scanner_scan_duration_seconds_bucket{le=\"0.1\"} 0\n";
    oss << "scanner_scan_duration_seconds_bucket{le=\"0.5\"} 0\n";
    oss << "scanner_scan_duration_seconds_bucket{le=\"1.0\"} 0\n";
    oss << "scanner_scan_duration_seconds_bucket{le=\"+Inf\"} 0\n";
    oss << "scanner_scan_duration_seconds_sum 0\n";
    oss << "scanner_scan_duration_seconds_count 0\n";
    
    response.body = oss.str();
    return response;
}

std::string HttpServer::toJson(const ScanResult& result) {
    std::ostringstream oss;
    oss << "{\n";
    oss << "  \"datasetId\": \"" << result.datasetId << "\",\n";
    oss << "  \"totalRows\": " << result.totalRows << ",\n";
    oss << "  \"totalColumns\": " << result.totalColumns << ",\n";
    oss << "  \"scanDurationMs\": " << result.scanDuration.count() << ",\n";
    oss << "  \"throughputMBps\": " << result.throughputMBps << ",\n";
    oss << "  \"schemaDriftDetected\": " << (result.schemaDriftDetected ? "true" : "false") << ",\n";
    oss << "  \"columnResults\": [\n";
    
    for (size_t i = 0; i < result.columnResults.size(); ++i) {
        const auto& col = result.columnResults[i];
        oss << "    {\n";
        oss << "      \"columnName\": \"" << col.columnName << "\",\n";
        oss << "      \"totalRecords\": " << col.totalRecords << ",\n";
        oss << "      \"nullCount\": " << col.nullCount << ",\n";
        oss << "      \"validCount\": " << col.validCount << ",\n";
        oss << "      \"invalidCount\": " << col.invalidCount << ",\n";
        oss << "      \"validationRate\": " << col.validationRate << "\n";
        oss << "    }" << (i < result.columnResults.size() - 1 ? "," : "") << "\n";
    }
    
    oss << "  ]\n";
    oss << "}";
    return oss.str();
}

std::string HttpServer::toJson(const ValidationResult& result) {
    std::ostringstream oss;
    oss << "{\n";
    oss << "  \"passed\": " << (result.passed ? "true" : "false") << ",\n";
    oss << "  \"violationCount\": " << result.violationCount << ",\n";
    oss << "  \"message\": \"" << result.message << "\",\n";
    oss << "  \"sampleViolations\": [";
    
    for (size_t i = 0; i < result.sampleViolations.size(); ++i) {
        oss << "\"" << result.sampleViolations[i] << "\"";
        if (i < result.sampleViolations.size() - 1) oss << ", ";
    }
    
    oss << "]\n}";
    return oss.str();
}

std::string HttpServer::toJson(const SchemaDriftResult& result) {
    std::ostringstream oss;
    oss << "{\n";
    oss << "  \"driftDetected\": " << (result.driftDetected ? "true" : "false") << ",\n";
    oss << "  \"summary\": \"" << result.summary << "\",\n";
    oss << "  \"addedColumns\": [";
    
    for (size_t i = 0; i < result.addedColumns.size(); ++i) {
        oss << "\"" << result.addedColumns[i] << "\"";
        if (i < result.addedColumns.size() - 1) oss << ", ";
    }
    
    oss << "],\n  \"removedColumns\": [";
    
    for (size_t i = 0; i < result.removedColumns.size(); ++i) {
        oss << "\"" << result.removedColumns[i] << "\"";
        if (i < result.removedColumns.size() - 1) oss << ", ";
    }
    
    oss << "],\n  \"typeChangedColumns\": [";
    
    for (size_t i = 0; i < result.typeChangedColumns.size(); ++i) {
        oss << "\"" << result.typeChangedColumns[i] << "\"";
        if (i < result.typeChangedColumns.size() - 1) oss << ", ";
    }
    
    oss << "]\n}";
    return oss.str();
}

} // namespace dqe
