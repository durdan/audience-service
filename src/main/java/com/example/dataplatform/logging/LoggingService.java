package com.example.dataplatform.logging;

import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.springframework.stereotype.Service;

/**
 * Service responsible for centralized logging operations
 */
@Service
public class LoggingService {
    
    private static final Logger logger = LoggerFactory.getLogger(LoggingService.class);
    
    public void logOperation(String operation, String details) {
        logger.info("Operation: {} - Details: {}", operation, details);
    }
    
    public void logError(String operation, String error) {
        logger.error("Operation: {} - Error: {}", operation, error);
    }
}