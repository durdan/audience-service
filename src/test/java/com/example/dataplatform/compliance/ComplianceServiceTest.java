package com.example.dataplatform.compliance;

import org.junit.jupiter.api.Test;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.boot.test.context.SpringBootTest;
import org.springframework.test.context.ActiveProfiles;

import static org.assertj.core.api.Assertions.assertThat;

@SpringBootTest
@ActiveProfiles("test")
class ComplianceServiceTest {

    @Autowired
    private ComplianceService complianceService;

    @Test
    void shouldValidateCompliantData() {
        boolean result = complianceService.validateCompliance("valid data");
        assertThat(result).isTrue();
    }

    @Test
    void shouldRejectNullData() {
        boolean result = complianceService.validateCompliance(null);
        assertThat(result).isFalse();
    }

    @Test
    void shouldRejectEmptyData() {
        boolean result = complianceService.validateCompliance("   ");
        assertThat(result).isFalse();
    }
}