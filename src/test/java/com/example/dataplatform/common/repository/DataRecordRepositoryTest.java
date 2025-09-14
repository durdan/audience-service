package com.example.dataplatform.common.repository;

import com.example.dataplatform.common.entity.DataRecord;
import org.junit.jupiter.api.Test;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.boot.test.autoconfigure.orm.jpa.DataJpaTest;
import org.springframework.test.context.ActiveProfiles;

import static org.assertj.core.api.Assertions.assertThat;

@DataJpaTest
@ActiveProfiles("test")
class DataRecordRepositoryTest {

    @Autowired
    private DataRecordRepository repository;

    @Test
    void shouldSaveAndRetrieveDataRecord() {
        DataRecord record = new DataRecord("test content");
        
        DataRecord saved = repository.save(record);
        
        assertThat(saved.getId()).isNotNull();
        assertThat(saved.getContent()).isEqualTo("test content");
        assertThat(saved.getCreatedAt()).isNotNull();
    }
}