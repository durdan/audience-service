package com.example.security.service;

import org.springframework.stereotype.Service;

import java.util.Map;
import java.util.concurrent.ConcurrentHashMap;

@Service
public class ApiKeyService {

    private final Map<String, String> apiKeys = new ConcurrentHashMap<>();

    public ApiKeyService() {
        // Initialize with some demo API keys
        apiKeys.put("demo-key-123", "client-1");
        apiKeys.put("demo-key-456", "client-2");
        apiKeys.put("admin-key-789", "admin-client");
    }

    public boolean isValidApiKey(String apiKey) {
        if (apiKey == null || apiKey.trim().isEmpty()) {
            return false;
        }
        return apiKeys.containsKey(apiKey);
    }

    public String getClientId(String apiKey) {
        return apiKeys.get(apiKey);
    }

    public void addApiKey(String apiKey, String clientId) {
        if (apiKey == null || clientId == null) {
            throw new IllegalArgumentException("API key and client ID cannot be null");
        }
        apiKeys.put(apiKey, clientId);
    }

    public void removeApiKey(String apiKey) {
        apiKeys.remove(apiKey);
    }
}