package com.example.dataplatform.ingestion;

import org.junit.jupiter.api.Test;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.boot.test.context.SpringBootTest;
import org.springframework.test.context.ActiveProfiles;

import static org.assertj.core.api.Assertions.assertThat;

@SpringBootTest
@ActiveProfiles("test")
class IngestionServiceTest {

    @Autowired
    private IngestionService ingestionService;

    @Test
    void shouldIngestData() {
        String testData = "test data";
        String result = ingestionService.ingestData(testData);
        
        assertThat(result).isEqualTo("Data ingested: test data");
    }
}