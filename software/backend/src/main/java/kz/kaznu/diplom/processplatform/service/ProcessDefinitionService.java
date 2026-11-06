package kz.kaznu.diplom.processplatform.service;

import kz.kaznu.diplom.processplatform.api.dto.DeployProcessRequest;
import kz.kaznu.diplom.processplatform.api.InvalidProcessDefinitionException;
import kz.kaznu.diplom.processplatform.api.dto.ProcessDefinitionResponse;
import kz.kaznu.diplom.processplatform.ai.FormMetadataParser;
import org.flowable.engine.RepositoryService;
import org.flowable.bpmn.model.BpmnModel;
import org.flowable.engine.repository.Deployment;
import org.flowable.engine.repository.ProcessDefinition;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;

import java.util.List;
import java.util.Objects;

@Service
public class ProcessDefinitionService {

    private final RepositoryService repositoryService;
    private final FormMetadataParser formMetadataParser;

    public ProcessDefinitionService(RepositoryService repositoryService, FormMetadataParser formMetadataParser) {
        this.repositoryService = repositoryService;
        this.formMetadataParser = formMetadataParser;
    }

    @Transactional
    public ProcessDefinitionResponse deploy(String tenantId, DeployProcessRequest request) {
        Deployment deployment = repositoryService.createDeployment()
                .name(request.name())
                .tenantId(tenantId)
                .addString(request.processKey() + ".bpmn20.xml", request.bpmnXml())
                .deploy();

        List<ProcessDefinition> definitions = repositoryService.createProcessDefinitionQuery()
                .deploymentId(deployment.getId())
                .processDefinitionTenantId(tenantId)
                .list();

        if (definitions.size() != 1 || !Objects.equals(definitions.get(0).getKey(), request.processKey())) {
            throw new InvalidProcessDefinitionException(
                    "The BPMN deployment must contain one process whose id matches processKey.");
        }
        return toResponse(definitions.get(0));
    }

    @Transactional(readOnly = true)
    public List<ProcessDefinitionResponse> list(String tenantId) {
        return repositoryService.createProcessDefinitionQuery()
                .processDefinitionTenantId(tenantId)
                .latestVersion()
                .list()
                .stream()
                .map(this::toResponse)
                .toList();
    }

    private ProcessDefinitionResponse toResponse(ProcessDefinition definition) {
        BpmnModel model = repositoryService.getBpmnModel(definition.getId());
        return new ProcessDefinitionResponse(
                definition.getId(),
                definition.getKey(),
                definition.getName(),
                definition.getVersion(),
                definition.getTenantId(),
                formMetadataParser.parse(model.getMainProcess().getDocumentation()));
    }
}
