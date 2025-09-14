package com.example.security.service;

import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.Test;

import static org.junit.jupiter.api.Assertions.*;

class ApiKeyServiceTest {

    private ApiKeyService apiKeyService;

    @BeforeEach
    void setUp() {
        apiKeyService = new ApiKeyService();
    }

    @Test
    void shouldValidateExistingApiKey() {
        assertTrue(apiKeyService.isValidApiKey("demo-key-123"));
        assertEquals("client-1", apiKeyService.getClientId("demo-key-123"));
    }

    @Test
    void shouldRejectInvalidApiKey() {
        assertFalse(apiKeyService.isValidApiKey("invalid-key"));
        assertFalse(apiKeyService.isValidApiKey(null));
        assertFalse(apiKeyService.isValidApiKey(""));
        assertFalse(apiKeyService.isValidApiKey("   "));
    }

    @Test
    void shouldAddAndRemoveApiKeys() {
        String newKey = "new-key-999";
        String clientId = "new-client";
        
        apiKeyService.addApiKey(newKey, clientId);
        assertTrue(apiKeyService.isValidApiKey(newKey));
        assertEquals(clientId, apiKeyService.getClientId(newKey));
        
        apiKeyService.removeApiKey(newKey);
        assertFalse(apiKeyService.isValidApiKey(newKey));
    }

    @Test
    void shouldThrowExceptionForNullValues() {
        assertThrows(IllegalArgumentException.class, 
            () -> apiKeyService.addApiKey(null, "client"));
        assertThrows(IllegalArgumentException.class, 
            () -> apiKeyService.addApiKey("key", null));
    }
}