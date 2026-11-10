package kz.kaznu.diplom.processplatform.api.dto;

public record TaskAnalyticsResponse(
        String processDefinitionKey,
        String taskDefinitionKey,
        String taskName,
        long completedCount,
        double averageDurationSeconds,
        double medianDurationSeconds,
        double maxDurationSeconds) {
}
