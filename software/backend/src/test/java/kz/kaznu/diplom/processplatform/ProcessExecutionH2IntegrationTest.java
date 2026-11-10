package kz.kaznu.diplom.processplatform;

import kz.kaznu.diplom.processplatform.api.dto.DeployProcessRequest;
import kz.kaznu.diplom.processplatform.api.dto.ProcessDefinitionResponse;
import kz.kaznu.diplom.processplatform.api.dto.ProcessInstanceResponse;
import kz.kaznu.diplom.processplatform.api.dto.StartProcessRequest;
import kz.kaznu.diplom.processplatform.api.dto.TaskPageResponse;
import kz.kaznu.diplom.processplatform.api.ResourceNotFoundException;
import kz.kaznu.diplom.processplatform.service.ProcessDefinitionService;
import kz.kaznu.diplom.processplatform.service.ProcessAnalyticsService;
import kz.kaznu.diplom.processplatform.service.ProcessInstanceService;
import kz.kaznu.diplom.processplatform.service.ProcessTaskService;
import org.junit.jupiter.api.Test;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.boot.test.context.SpringBootTest;
import org.springframework.boot.test.mock.mockito.MockBean;
import org.springframework.core.io.ClassPathResource;
import org.springframework.security.oauth2.jwt.JwtDecoder;

import java.nio.charset.StandardCharsets;
import java.util.Map;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertThrows;
import static org.junit.jupiter.api.Assertions.assertTrue;

@SpringBootTest(properties = {
        "spring.datasource.url=jdbc:h2:mem:process-platform-test;DB_CLOSE_DELAY=-1",
        "spring.datasource.driver-class-name=org.h2.Driver",
        "spring.datasource.username=sa",
        "spring.datasource.password="
})
class ProcessExecutionH2IntegrationTest {

    @MockBean
    JwtDecoder jwtDecoder;

    @Autowired
    ProcessDefinitionService definitionService;

    @Autowired
    ProcessInstanceService instanceService;

    @Autowired
    ProcessTaskService taskService;

    @Autowired
    ProcessAnalyticsService analyticsService;

    @Test
    void executesTenantScopedApprovalFlow() throws Exception {
        ClassPathResource bpmnResource = new ClassPathResource("processes/approval-example.bpmn20.xml");
        String bpmnXml;
        try (var inputStream = bpmnResource.getInputStream()) {
            bpmnXml = new String(inputStream.readAllBytes(), StandardCharsets.UTF_8);
        }

        ProcessDefinitionResponse deployed = definitionService.deploy(
                "tenant-a",
                new DeployProcessRequest("approvalExample", "Approval example", bpmnXml));
        assertEquals("tenant-a", deployed.tenantId());
        assertEquals("requestDescription", deployed.startFormFields().get(0).id());
        assertEquals(1, definitionService.list("tenant-a").size());
        assertTrue(definitionService.list("tenant-b").isEmpty());

        ProcessInstanceResponse started = instanceService.start(
                "tenant-a",
                "initiator",
                "approvalExample",
                new StartProcessRequest("case-1", Map.of("requestDescription", "Test request")));
        assertEquals("RUNNING", started.status());
        assertThrows(
                ResourceNotFoundException.class,
                () -> instanceService.get("tenant-a", "unrelated-user", started.id()));
        assertThrows(
                ResourceNotFoundException.class,
                () -> instanceService.get("tenant-b", "initiator", started.id()));
        assertEquals("RUNNING", instanceService.get("tenant-a", "reviewer", started.id()).status());

        TaskPageResponse tasks = taskService.listAssigned("tenant-a", "reviewer", 0, 20);
        assertEquals(1, tasks.items().size());
        assertEquals("reviewComment", tasks.items().get(0).formFields().get(0).id());
        assertTrue(taskService.listAssigned("tenant-b", "reviewer", 0, 20).items().isEmpty());
        assertThrows(
                ResourceNotFoundException.class,
                () -> taskService.completeAssigned("tenant-b", "reviewer", tasks.items().get(0).id(), Map.of()));
        taskService.completeAssigned("tenant-a", "reviewer", tasks.items().get(0).id(), Map.of());

        assertEquals("COMPLETED", instanceService.get("tenant-a", "initiator", started.id()).status());
        assertEquals("COMPLETED", instanceService.get("tenant-a", "reviewer", started.id()).status());

        var analytics = analyticsService.summarize("tenant-a", 30, java.time.Instant.now());
        assertEquals(1, analytics.tasks().size());
        assertEquals("approvalExample", analytics.tasks().get(0).processDefinitionKey());
        assertEquals(1, analytics.tasks().get(0).completedCount());
        assertTrue(analytics.tasks().get(0).medianDurationSeconds() >= 0);
        assertTrue(analyticsService.summarize("tenant-b", 30, java.time.Instant.now()).tasks().isEmpty());
    }
}
