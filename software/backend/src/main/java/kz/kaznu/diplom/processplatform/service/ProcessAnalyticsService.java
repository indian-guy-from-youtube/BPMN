package kz.kaznu.diplom.processplatform.service;

import kz.kaznu.diplom.processplatform.api.dto.ProcessAnalyticsResponse;
import kz.kaznu.diplom.processplatform.api.dto.TaskAnalyticsResponse;
import org.flowable.engine.HistoryService;
import org.flowable.engine.RepositoryService;
import org.flowable.engine.history.HistoricActivityInstance;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;

import java.time.Duration;
import java.time.Instant;
import java.time.temporal.ChronoUnit;
import java.util.ArrayList;
import java.util.Comparator;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;

@Service
public class ProcessAnalyticsService {

    private final HistoryService historyService;
    private final RepositoryService repositoryService;

    public ProcessAnalyticsService(HistoryService historyService, RepositoryService repositoryService) {
        this.historyService = historyService;
        this.repositoryService = repositoryService;
    }

    @Transactional(readOnly = true)
    public ProcessAnalyticsResponse summarize(String tenantId, int days, Instant now) {
        Instant from = now.minus(days, ChronoUnit.DAYS);
        List<HistoricActivityInstance> activities = historyService
                .createHistoricActivityInstanceQuery()
                .activityTenantId(tenantId)
                .activityType("userTask")
                .finished()
                .finishedAfter(java.util.Date.from(from))
                .finishedBefore(java.util.Date.from(now))
                .list();

        Map<TaskKey, List<Long>> durations = new LinkedHashMap<>();
        Map<TaskKey, String> names = new LinkedHashMap<>();
        for (HistoricActivityInstance activity : activities) {
            if (activity.getStartTime() == null || activity.getEndTime() == null) {
                continue;
            }
            long duration = Duration.between(
                    activity.getStartTime().toInstant(),
                    activity.getEndTime().toInstant()).toMillis();
            if (duration < 0) {
                continue;
            }
            String processDefinitionKey = repositoryService
                    .getProcessDefinition(activity.getProcessDefinitionId())
                    .getKey();
            TaskKey key = new TaskKey(processDefinitionKey, activity.getActivityId());
            durations.computeIfAbsent(key, ignored -> new ArrayList<>()).add(duration);
            names.putIfAbsent(key, activity.getActivityName());
        }

        List<TaskAnalyticsResponse> tasks = durations.entrySet().stream()
                .map(entry -> toResponse(entry.getKey(), names.get(entry.getKey()), entry.getValue()))
                .sorted(Comparator.comparingDouble(TaskAnalyticsResponse::averageDurationSeconds).reversed())
                .toList();
        return new ProcessAnalyticsResponse(now, from, now, tasks);
    }

    private TaskAnalyticsResponse toResponse(TaskKey key, String taskName, List<Long> values) {
        List<Long> sorted = values.stream().sorted().toList();
        double average = values.stream().mapToLong(Long::longValue).average().orElse(0);
        double median = sorted.size() % 2 == 1
                ? sorted.get(sorted.size() / 2)
                : (sorted.get(sorted.size() / 2 - 1) + sorted.get(sorted.size() / 2)) / 2.0;
        double max = sorted.get(sorted.size() - 1);
        return new TaskAnalyticsResponse(
                key.processDefinitionKey(),
                key.taskDefinitionKey(),
                taskName == null ? key.taskDefinitionKey() : taskName,
                values.size(),
                toSeconds(average),
                toSeconds(median),
                toSeconds(max));
    }

    private static double toSeconds(double millis) {
        return Math.round(millis / 10.0) / 100.0;
    }

    private record TaskKey(String processDefinitionKey, String taskDefinitionKey) {
    }
}
