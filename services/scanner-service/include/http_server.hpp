#ifndef HTTP_SERVER_HPP
#define HTTP_SERVER_HPP

#include "scanner.hpp"
#include "validator.hpp"
#include "schema_checker.hpp"
#include <string>
#include <functional>
#include <unordered_map>

namespace dqe {

/**
 * HTTP request structure
 */
struct HttpRequest {
    std::string method;
    std::string path;
    std::unordered_map<std::string, std::string> headers;
    std::string body;
};

/**
 * HTTP response structure
 */
struct HttpResponse {
    int statusCode;
    std::unordered_map<std::string, std::string> headers;
    std::string body;
    
    HttpResponse() : statusCode(200) {
        headers["Content-Type"] = "application/json";
    }
};

/**
 * Simple HTTP server for scanner service
 */
class HttpServer {
public:
    HttpServer(int port);
    ~HttpServer();
    
    /**
     * Start the server
     */
    void start();
    
    /**
     * Stop the server
     */
    void stop();
    
    /**
     * Register route handler
     */
    void registerRoute(const std::string& method, 
                      const std::string& path,
                      std::function<HttpResponse(const HttpRequest&)> handler);

private:
    int port_;
    bool running_;
    DataScanner scanner_;
    Validator validator_;
    SchemaChecker schemaChecker_;
    
    std::unordered_map<std::string, 
        std::function<HttpResponse(const HttpRequest&)>> routes_;
    
    /**
     * Handle incoming request
     */
    HttpResponse handleRequest(const HttpRequest& request);
    
    /**
     * Route handlers
     */
    HttpResponse handleHealthCheck(const HttpRequest& request);
    HttpResponse handleScanRequest(const HttpRequest& request);
    HttpResponse handleValidateRequest(const HttpRequest& request);
    HttpResponse handleSchemaCheck(const HttpRequest& request);
    HttpResponse handleMetrics(const HttpRequest& request);
    
    /**
     * Parse HTTP request
     */
    HttpRequest parseRequest(const std::string& rawRequest);
    
    /**
     * Build HTTP response string
     */
    std::string buildResponse(const HttpResponse& response);
    
    /**
     * JSON helpers
     */
    std::string toJson(const ScanResult& result);
    std::string toJson(const ValidationResult& result);
    std::string toJson(const SchemaDriftResult& result);
};

} // namespace dqe

#endif // HTTP_SERVER_HPP
