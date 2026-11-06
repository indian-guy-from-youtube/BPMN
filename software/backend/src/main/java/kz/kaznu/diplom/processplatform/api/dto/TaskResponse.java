package kz.kaznu.diplom.processplatform.api.dto;

import java.time.Instant;
import java.util.List;

public record TaskResponse(
        String id,
        String name,
        String processInstanceId,
        String assignee,
        Instant createdAt,
        List<FormFieldResponse> formFields) {
}
