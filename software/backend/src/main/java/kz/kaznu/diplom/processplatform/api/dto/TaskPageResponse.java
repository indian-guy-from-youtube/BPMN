package kz.kaznu.diplom.processplatform.api.dto;

import java.util.List;

public record TaskPageResponse(
        int page,
        int size,
        boolean hasNext,
        List<TaskResponse> items) {
}
