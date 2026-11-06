# Архитектурная основа

## Контекст и контейнеры

```mermaid
flowchart LR
    Analyst["Аналитик процесса"]
    Employee["Инициатор / исполнитель"]
    Web["Web SPA/PWA<br/>React + TypeScript<br/>BPMN editor, forms, Inbox"]
    Auth["Keycloak<br/>OIDC, JWT, roles"]
    Api["Backend API<br/>Spring Boot 3 / Java 21"]
    Engine["Flowable 7<br/>BPMN process engine"]
    Db[("PostgreSQL<br/>Flowable persistence")]
    Ai["LLM provider<br/>optional, later stage"]

    Analyst --> Web
    Employee --> Web
    Web <-->|OIDC login| Auth
    Web -->|JWT + REST| Api
    Api -->|verify issuer/signature and claims| Auth
    Api -->|tenant-scoped engine services| Engine
    Engine <--> Db
    Api -. later: AI generation .-> Ai
```

## Компонентная граница stage 1–3

```mermaid
flowchart TB
    subgraph API["Spring Boot application"]
        Security["OAuth2 Resource Server<br/>JWT validation"]
        Tenant["TenantIdResolver<br/>tenant_id claim"]
        Definition["ProcessDefinitionController"]
        Instance["ProcessInstanceController"]
        Task["TaskController"]
        Services["Tenant-scoped Flowable services"]
        Errors["ProblemDetail error mapping"]
        Security --> Tenant
        Tenant --> Definition
        Tenant --> Instance
        Tenant --> Task
        Definition --> Services
        Instance --> Services
        Task --> Services
        Definition --> Errors
        Instance --> Errors
        Task --> Errors
    end
    Services --> Engine["Flowable 7"]
    Engine --> PostgreSQL[("PostgreSQL")]
    Keycloak["Keycloak issuer"] --> Security
```

## Логическая ER-модель процесса

```mermaid
erDiagram
    TENANT ||--o{ PROCESS_DEFINITION : scopes
    PROCESS_DEFINITION ||--o{ PROCESS_INSTANCE : starts
    PROCESS_INSTANCE ||--o{ RUNTIME_TASK : creates
    PROCESS_INSTANCE ||--o{ HISTORIC_ACTIVITY : records
    USER ||--o{ RUNTIME_TASK : assigned_to
    USER ||--o{ PROCESS_INSTANCE : starts

    TENANT {
        string tenant_id "JWT claim; logical boundary, not a custom table"
    }
    USER {
        string subject "JWT sub from identity provider"
        string tenant_id "validated claim"
    }
    PROCESS_DEFINITION {
        string definition_id
        string process_key
        int version
        string tenant_id
    }
    PROCESS_INSTANCE {
        string instance_id
        string definition_id
        string business_key
        string tenant_id
        string state
    }
    RUNTIME_TASK {
        string task_id
        string instance_id
        string assignee
        string tenant_id
        string task_name
    }
    HISTORIC_ACTIVITY {
        string activity_id
        string instance_id
        string activity_name
        datetime started_at
        datetime ended_at
    }
```

The ER diagram is a logical view of the Flowable-managed records and identity claims, not a hand-authored database migration. Exact physical table names/columns depend on the Flowable release and must not be changed directly.

## Архитектурные решения и ограничения

1. **Исполнение процессов:** Flowable 7 остаётся владельцем BPMN-версий, экземпляров и задач.
2. **Хранение:** PostgreSQL — хранилище persistence Flowable для этого deployment.
3. **Аутентификация:** API — OAuth2 Resource Server; Keycloak выступает issuer. Ни один клиентский tenant-заголовок не является источником доступа.
4. **Tenant isolation:** verified JWT claim `tenant_id` обязателен; tenant передаётся в deployment/start и все process/task/history queries. Это логическое разделение в одной БД, не отдельная схема/БД на tenant.
5. **AI/DSL:** backend принимает текстовый запрос на черновик, валидирует JSON DSL по схеме и семантике, затем преобразует его в BPMN. Генерация использует настроенный OpenAI-compatible endpoint; публикация остаётся отдельным действием аналитика.
6. **Задачи:** первая вертикаль поддерживает задачи, назначенные на JWT subject. Candidate groups, delegation, escalations и уведомления отложены.
7. **Разделение доступа:** настоящие Keycloak scopes/claims должны быть настроены согласованно; пример API scopes не заменяет проверку политики заказчика.

## Семантические проверки JSON DSL

После валидации JSON Schema отдельный validator перед трансляцией должен проверить:

- уникальность `process.key`, ID ролей, полей, элементов и flow;
- существование `sourceRef`/`targetRef`, `roleRef`, `formFieldRefs` и `defaultFlowRef`;
- наличие одного достижимого start event, как минимум одного end event и отсутствие недостижимых элементов;
- допустимость числа исходящих/входящих переходов для типа элемента;
- наличие условий для ветвей exclusive gateway (кроме default flow);
- отсутствие циклов/конструкций, которые не входят в ограниченный MVP.

Backend stage 5 выполняет проверки уникальности ID и ссылок, ролей и полей, количества входов/выходов start/task/gateway/end элементов, безопасного подмножества сравнительных gateway expressions, достижимости всех элементов и отсутствия циклов. Затем транслятор строит BPMN 2.0 XML и диаграммную геометрию. Реальные назначения ролей и форм в engine ещё не настроены.

## Не реализовано на stage 1–3

Не реализованы dynamic forms, полноценная групповая RBAC, аналитика/SLA, Kubernetes/Helm и промышленная конфигурация Keycloak. AI endpoint требует доступного настроенного провайдера; см. [backend README](../../../backend/README.md).
