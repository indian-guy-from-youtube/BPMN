package kz.kaznu.diplom.processplatform.service;

import kz.kaznu.diplom.processplatform.api.ResourceNotFoundException;
import kz.kaznu.diplom.processplatform.ai.FormMetadataParser;
import kz.kaznu.diplom.processplatform.api.dto.TaskPageResponse;
import kz.kaznu.diplom.processplatform.api.dto.TaskResponse;
import org.flowable.bpmn.model.BpmnModel;
import org.flowable.bpmn.model.FlowElement;
import org.flowable.engine.RepositoryService;
import org.flowable.engine.TaskService;
import org.flowable.task.api.Task;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;

import java.time.Instant;
import java.util.List;
import java.util.Map;

@Service
public class ProcessTaskService {

    private final TaskService taskService;
    private final RepositoryService repositoryService;
    private final FormMetadataParser formMetadataParser;

    public ProcessTaskService(
            TaskService taskService,
            RepositoryService repositoryService,
            FormMetadataParser formMetadataParser) {
        this.taskService = taskService;
        this.repositoryService = repositoryService;
        this.formMetadataParser = formMetadataParser;
    }

    @Transactional(readOnly = true)
    public TaskPageResponse listAssigned(String tenantId, String subject, int page, int size) {
        int offset = Math.multiplyExact(page, size);
        List<Task> tasks = taskService.createTaskQuery()
                .taskTenantId(tenantId)
                .taskAssignee(subject)
                .orderByTaskCreateTime()
                .asc()
                .listPage(offset, size + 1);
        boolean hasNext = tasks.size() > size;
        List<TaskResponse> items = tasks.stream()
                .limit(size)
                .map(this::toResponse)
                .toList();
        return new TaskPageResponse(page, size, hasNext, items);
    }

    @Transactional
    public void completeAssigned(String tenantId, String subject, String taskId, Map<String, Object> variables) {
        Task task = taskService.createTaskQuery()
                .taskId(taskId)
                .taskTenantId(tenantId)
                .taskAssignee(subject)
                .singleResult();
        if (task == null) {
            throw new ResourceNotFoundException("Assigned task");
        }
        taskService.complete(task.getId(), variables);
    }

    private TaskResponse toResponse(Task task) {
        Instant createdAt = task.getCreateTime() == null ? null : task.getCreateTime().toInstant();
        BpmnModel model = repositoryService.getBpmnModel(task.getProcessDefinitionId());
        FlowElement flowElement = model.getMainProcess().getFlowElement(task.getTaskDefinitionKey());
        return new TaskResponse(
                task.getId(),
                task.getName(),
                task.getProcessInstanceId(),
                task.getAssignee(),
                createdAt,
                formMetadataParser.parse(flowElement == null ? null : flowElement.getDocumentation()));
    }
}
