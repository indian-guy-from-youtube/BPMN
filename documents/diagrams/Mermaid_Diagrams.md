# Mermaid-диаграммы дипломного проекта

**Тема:** Разработка информационной системы моделирования и исполнения бизнес-процессов (low-code платформы) с генерацией BPMN-схем по текстовому описанию на основе больших языковых моделей
**Кафедра:** «Информационные системы», КазНУ им. аль-Фараби

---

## Диаграмма 1. Сквозной жизненный цикл выполнения ВКР (8 этапов: ЧТО, ГДЕ и КАК)

```mermaid
flowchart TD
    classDef stage fill:#f8fafc,stroke:#3b82f6,stroke-width:2px,color:#1e293b;
    classDef note fill:#eff6ff,stroke:#60a5fa,stroke-width:1px,color:#1e3a8a;
    classDef milestone fill:#ecfdf5,stroke:#10b981,stroke-width:2px,color:#065f46;

    subgraph STAGE1 ["1. Предпроектный анализ и ТЗ (Недели 1–2)"]
        direction TB
        A1["<b>ЧТО:</b> Сбор регламентов (отпуск, командировки, закупки). Фиксация времени AS-IS"]:::stage
        A2["<b>ГДЕ:</b> documents/project/docs/requirements/, Draw.io, MS Word"]:::note
        A3["<b>КАК:</b> Интервью, схемы AS-IS в BPMN, замер хронометража, ТЗ по ГОСТ 34.602-2020"]:::stage
        M1(["ИТОГ: Утвержденное ТЗ и метрики AS-IS"]):::milestone
        A1 --> A2 --> A3 --> M1
    end

    subgraph STAGE2 ["2. Системное проектирование (Недели 3–4)"]
        direction TB
        B1["<b>ЧТО:</b> C4-архитектура, ER-модель БД, спецификация промежуточного JSON DSL"]:::stage
        B2["<b>ГДЕ:</b> documents/contracts/schemas/process-dsl.schema.json, documents/project/docs/architecture/, PlantUML"]:::note
        B3["<b>КАК:</b> Описание схемы DSL, изоляция tenant_id в PostgreSQL, контракты OpenAPI"]:::stage
        M2(["ИТОГ: JSON Schema DSL, C4-диаграммы, OpenAPI.yaml"]):::milestone
        B1 --> B2 --> B3 --> M2
    end

    subgraph STAGE3 ["3. Ядро бэкенда и движок Flowable (Недели 5–7)"]
        direction TB
        C1["<b>ЧТО:</b> Spring Boot 3 + Flowable 7, мультиарендность, авторизация Keycloak"]:::stage
        C2["<b>ГДЕ:</b> software/backend/ (Java 21, Spring Boot, PostgreSQL 16, Keycloak OIDC)"]:::note
        C3["<b>КАК:</b> TenantContextHolder по JWT, ProcessInstanceService, TaskService, Testcontainers"]:::stage
        M3(["ИТОГ: Защищенный Multi-tenant REST API и движок исполнения"]):::milestone
        C1 --> C2 --> C3 --> M3
    end

    subgraph STAGE4 ["4. Веб-интерфейс и конструктор форм (Недели 8–10)"]
        direction TB
        D1["<b>ЧТО:</b> Графический редактор BPMN, рендерер веб-форм, кабинет задач (Inbox)"]:::stage
        D2["<b>ГДЕ:</b> frontend/ (TypeScript, React 18, Vite, TailwindCSS, bpmn-js, PWA)"]:::note
        D3["<b>КАК:</b> Интеграция bpmn-js (палитра 1.0), генерация форм по JSON Schema, Service Worker"]:::stage
        M4(["ИТОГ: SPA/PWA клиент с BPMN-холстом и порталом задач"]):::milestone
        D1 --> D2 --> D3 --> M4
    end

    subgraph STAGE5 ["5. ИИ-модуль генерации схем (Недели 11–13)"]
        direction TB
        E1["<b>ЧТО:</b> Синтез процессов из текста через LLM с контуром Self-Correction"]:::stage
        E2["<b>ГДЕ:</b> software/backend/ai/ (Spring AI / LangChain4j, Ollama / Cloud API)"]:::note
        E3["<b>КАК:</b> Текст -> LLM -> JSON DSL -> Валидация схемы и графа -> Трансляция в BPMN XML"]:::stage
        M5(["ИТОГ: ИИ-генератор с валидностью схем ≥ 90% и тестовый датасет"]):::milestone
        E1 --> E2 --> E3 --> M5
    end

    subgraph STAGE6 ["6. Процессная аналитика (Недели 14–15)"]
        direction TB
        F1["<b>ЧТО:</b> Мониторинг регламентов, контроль SLA, выявление узких мест (bottlenecks)"]:::stage
        F2["<b>ГДЕ:</b> software/backend/analytics/ (Flowable History ACT_HI_*), software/frontend/ (Chart.js)"]:::note
        F3["<b>КАК:</b> Агрегация длительности шагов, тепловая карта задержек на графе, экспорт в CSV"]:::stage
        M6(["ИТОГ: Аналитический дашборд с тепловой картой задержек"]):::milestone
        F1 --> F2 --> F3 --> M6
    end

    subgraph STAGE7 ["7. DevOps, K8s и Нагрузочное тестирование (Недели 16–17)"]
        direction TB
        G1["<b>ЧТО:</b> Контейнеризация, оркестрация в Kubernetes, CI/CD в Jenkins, тесты k6"]:::stage
        G2["<b>ГДЕ:</b> infra/ (Dockerfiles, Helm charts, Jenkinsfile, k6 scripts)"]:::note
        G3["<b>КАК:</b> Helm-чарты (2 реплики backend, probes), Jenkins Quality Gate, тест 100 польз."]:::stage
        M7(["ИТОГ: Helm-чарты, CI/CD конвейер, протокол нагрузки (отклик < 500 мс)"]):::milestone
        G1 --> G2 --> G3 --> M7
    end

    subgraph STAGE8 ["8. Внедрение и Защита диплома (Недели 18–20)"]
        direction TB
        H1["<b>ЧТО:</b> Внедрение 3–5 процессов у заказчика, замер эффекта, пояснительная записка"]:::stage
        H2["<b>ГДЕ:</b> Стенд заказчика, диплом (ГОСТ 7.32 / СТ РК), слайды для ГАК"]:::note
        H3["<b>КАК:</b> Замер ускорения согласования (≥ 30%), подписанный Акт внедрения, демо-стенд"]:::stage
        M8(["ИТОГ: Готовая пояснительная записка, Акт внедрения и успешная защита"]):::milestone
        H1 --> H2 --> H3 --> M8
    end

    M1 --> B1
    M2 --> C1
    M3 --> D1
    M4 --> E1
    M5 --> F1
    M6 --> G1
    M7 --> H1
```

---

## Диаграмма 2. Алгоритм работы ИИ-модуля и цикл самоисправления (Self-Correction Loop)

```mermaid
flowchart TD
    classDef inputNode fill:#f0f9ff,stroke:#0284c7,stroke-width:2px;
    classDef aiNode fill:#faf5ff,stroke:#9333ea,stroke-width:2px;
    classDef checkNode fill:#fffbeb,stroke:#d97706,stroke-width:2px;
    classDef successNode fill:#f0fdf4,stroke:#16a34a,stroke-width:2px;
    classDef errorNode fill:#fef2f2,stroke:#dc2626,stroke-width:2px;

    Start(["Ввод текстового описания на русском языке"]):::inputNode --> PromptBuilder["Формирование промпта:<br/>• Системный промпт с правилами DSL<br/>• Схема полей и ролей<br/>• Few-Shot примеры (2-3 процесса)"]:::aiNode

    PromptBuilder --> InitRetry["Инициализация счетчика попыток:<br/>retry_count = 0"]:::aiNode
    InitRetry --> LLMCall["Обращение к LLM (Spring AI / Ollama / API)"]:::aiNode

    LLMCall --> RawJSON["Получение сырого ответа от LLM"]:::aiNode
    RawJSON --> CheckSyntax{"1. Синтаксис JSON валиден?"}:::checkNode

    CheckSyntax -- Нет --> IncRetry1["retry_count += 1<br/>Ошибка: Invalid JSON Syntax"]:::errorNode
    CheckSyntax -- Да --> CheckSchema{"2. Валидация по JSON Schema:<br/>• Соответствие типам<br/>• Наличие обязательных полей"}:::checkNode

    CheckSchema -- Ошибка схемы --> IncRetry2["retry_count += 1<br/>Ошибка: Schema Validation Mismatch"]:::errorNode
    CheckSchema -- Успех --> CheckGraph{"3. Топологическая валидация:<br/>• Достижимо ли конечное событие?<br/>• Нет ли изолированных тупиков?<br/>• Существуют ли роли и поля?"}:::checkNode

    CheckGraph -- Ошибка графа --> IncRetry3["retry_count += 1<br/>Ошибка: Graph Connectivity Error"]:::errorNode

    IncRetry1 --> CheckRetry{"retry_count < 3?"}:::checkNode
    IncRetry2 --> CheckRetry
    IncRetry3 --> CheckRetry

    CheckRetry -- Да --> CorrectionPrompt["Формирование промпта самокоррекции:<br/>'Твой предыдущий JSON содержит ошибки: [СТЕК ОШИБОК].<br/>Исправь структуру и верни только исправленный JSON DSL.'"]:::aiNode
    CorrectionPrompt --> LLMCall

    CheckRetry -- Нет --> FallbackError["Вывод понятного сообщения об ошибке аналитику.<br/>Переход в полностью ручной режим моделирования"]:::errorNode

    CheckGraph -- Успех --> ValidDSL[("Валидный промежуточный JSON DSL")]:::successNode

    ValidDSL --> Translator["Детерминированный транслятор:<br/>• Синтез BPMN 2.0 XML<br/>• Генерация координат элементов (BPMNDI)<br/>• Создание схем веб-форм (JSON Schema)"]:::successNode

    Translator --> BPMNEditor["Загрузка готовой схемы в редактор bpmn-js"]:::successNode
    BPMNEditor --> HumanReview["Визуальная проверка аналитиком:<br/>• Корректировка условий<br/>• Ручная публикация в Flowable"]:::inputNode
    HumanReview --> Deployed(["Процесс опубликован и готов к исполнению"]):::successNode
```

---

## Диаграмма 3. Архитектура программных компонентов системы (C4 Containers)

```mermaid
flowchart TB
    classDef client fill:#f0f9ff,stroke:#0284c7,stroke-width:2px;
    classDef backend fill:#f5f3ff,stroke:#7c3aed,stroke-width:2px;
    classDef external fill:#f8fafc,stroke:#64748b,stroke-width:2px;
    classDef database fill:#ecfdf5,stroke:#059669,stroke-width:2px;

    subgraph Users ["Пользователи платформы"]
        Analyst["Аналитик процессов<br/>(Создание и публикация)"]
        Employee["Сотрудник / Согласующий<br/>(Исполнение задач в PWA)"]
        Admin["Администратор<br/>(Управление tenant и ролями)"]
    end

    subgraph FrontendApp ["Клиентское веб-приложение (React, TypeScript, Vite)"]
        BPMN_Canvas["bpmn-js Canvas<br/>(Графическое моделирование)"]:::client
        Form_Renderer["Dynamic Form Builder<br/>(Рендерер по JSON Schema)"]:::client
        Task_Inbox["Кабинет задач (Inbox)<br/>(Фильтрация, SLA, согласование)"]:::client
        Analytics_Dash["Дашборд аналитики<br/>(Chart.js, узкие места)"]:::client
        AI_Chat["Интерфейс AI-генерации<br/>(Промпт-панель)"]:::client
    end

    subgraph SecurityZone ["Подсистема безопасности"]
        Keycloak["Keycloak Identity Server<br/>(OIDC / OAuth 2.0 / JWT / RBAC)"]:::external
    end

    subgraph BackendApp ["Серверное ядро (Java 21 / Spring Boot 3)"]
        TenantFilter["TenantContextFilter<br/>(Изоляция запросов по tenantId)"]:::backend
        ProcessController["Process & Task REST API<br/>(Контроллеры управления)"]:::backend
        FlowableEngine["Flowable 7 Process Engine<br/>(Исполнение BPMN, таймеры SLA)"]:::backend

        subgraph AISubsystem ["ИИ-подсистема"]
            PromptService["Prompt & Context Service"]:::backend
            DSLValidator["JSON Schema & Graph Validator"]:::backend
            BPMNTranslator["DSL to BPMN 2.0 XML Converter"]:::backend
        end

        AnalyticsService["Process History & SLA Service"]:::backend
    end

    subgraph ExternalAI ["Инференс языковой модели"]
        LLM["Большая языковая модель (LLM)<br/>(Локальный Ollama / Cloud API)"]:::external
    end

    subgraph DataTier ["Хранилище данных"]
        PostgreSQL[("База данных PostgreSQL 16<br/>• Таблицы Flowable ACT_*<br/>• Таблицы платформы (tenants, forms)<br/>• Журнал вызовов LLM")]:::database
    end

    subgraph InfraTier ["Инфраструктура и оркестрация"]
        K8s["Kubernetes Кластер<br/>(2 реплики Backend, Ingress, Helm)"]:::external
        CI_CD["Jenkins CI/CD + SonarQube"]:::external
        Monitoring["Prometheus & Grafana"]:::external
    end

    Analyst --> BPMN_Canvas
    Analyst --> AI_Chat
    Employee --> Task_Inbox
    Admin --> Keycloak

    FrontendApp <-->|Аутентификация OIDC| Keycloak
    FrontendApp <-->|REST API + Bearer Token| TenantFilter

    TenantFilter --> ProcessController
    ProcessController --> FlowableEngine
    ProcessController --> PromptService
    ProcessController --> AnalyticsService

    PromptService <-->|Spring AI / LangChain4j| LLM
    PromptService --> DSLValidator
    DSLValidator --> BPMNTranslator
    BPMNTranslator --> FlowableEngine

    FlowableEngine <--> PostgreSQL
    AnalyticsService <--> PostgreSQL

    K8s -. оркестрирует .-> BackendApp
    CI_CD -. развертывает .-> K8s
    Monitoring -. мониторит метрики .-> K8s
```

---

## Диаграмма 4. Жизненный цикл бизнес-процесса и экземпляра согласования (State Diagram)

```mermaid
stateDiagram-v2
    [*] --> Черновик: Аналитик вводит описание процесса

    state "Моделирование процесса" as Modeling {
        Черновик --> Генерация_DSL: Запрос в LLM
        Генерация_DSL --> Валидация_DSL: Проверка схемы и топологии
        Валидация_DSL --> Генерация_DSL: Ошибка (Self-Correction Loop < 3)
        Валидация_DSL --> Готовая_BPMN_Схема: Успех
        Готовая_BPMN_Схема --> Ручная_Корректировка: Правка в bpmn-js
        Ручная_Корректировка --> Опубликован: Версионирование v1.0
    }

    state "Исполнение экземпляра регламента" as Execution {
        Опубликован --> Экземпляр_Запущен: Инициатор заполнил стартовую форму
        Экземпляр_Запущен --> На_Согласовании_Руководитель: Назначена задача

        state На_Согласовании_Руководитель {
            [*] --> Ожидание_Действия
            Ожидание_Действия --> Таймер_SLA: Превышен регламентный срок
            Таймер_SLA --> Эскалация: Уведомление вышестоящему
        }

        На_Согласовании_Руководитель --> На_Доработке: Вернуть инициатору
        На_Доработке --> На_Согласовании_Руководитель: Исправлено инициатором

        На_Согласовании_Руководитель --> Отклонен: Решение «Отклонить»
        На_Согласовании_Руководитель --> На_Согласовании_Бухгалтерия: Решение «Согласовать»

        На_Согласовании_Бухгалтерия --> Согласован: Финальное подтверждение
    }

    Отклонен --> [*]: Экземпляр завершен (Архив)
    Согласован --> [*]: Экземпляр завершен (Архив)
```

---

## Диаграмма 5. Распределение работ между двумя участниками

```mermaid
flowchart LR
    classDef participant1 fill:#eff6ff,stroke:#2563eb,stroke-width:2px,color:#1e3a8a;
    classDef participant2 fill:#faf5ff,stroke:#9333ea,stroke-width:2px,color:#581c87;
    classDef shared fill:#ecfdf5,stroke:#10b981,stroke-width:2px,color:#065f46;

    subgraph Shared["Совместная работа"]
        S1["Этап 1: требования,<br/>AS-IS и исходные метрики"]:::shared
        S2["Этап 2: C4, ER, DSL и API-контракты;<br/>совместная фиксация интерфейсов"]:::shared
        S8["Этап 8: пилот, замер эффекта,<br/>ВКР, презентация и демо"]:::shared
    end

    subgraph Participant1["Участник 1 — серверная платформа и эксплуатация"]
        P1S3["Этап 3: backend, Flowable,<br/>multi-tenancy, Keycloak, REST API"]:::participant1
        P1S6["Этап 6: backend-аналитика,<br/>история процессов и SLA"]:::participant1
        P1S7["Этап 7: backend-контейнер,<br/>Helm/Kubernetes, CI/CD и k6"]:::participant1
    end

    subgraph Participant2["Участник 2 — моделирование и клиентские функции"]
        P2S4["Этап 4: BPMN-редактор,<br/>формы, Inbox и PWA"]:::participant2
        P2S5["Этап 5: AI-генерация,<br/>валидация DSL и трансляция в BPMN"]:::participant2
        P2S6["Этап 6: дашборд,<br/>карта задержек и экспорт"]:::participant2
        P2S7["Этап 7: frontend-сборка<br/>и контейнеризация"]:::participant2
    end

    S1 --> S2
    S2 --> P1S3
    S2 --> P2S4
    S2 --> P2S5
    P1S3 --> P2S4
    P1S3 --> P2S5
    P2S4 --> P2S5
    P1S3 --> P1S6
    P1S6 --> P2S6
    P2S4 --> P2S6
    P1S6 --> P1S7
    P2S6 --> P1S7
    P2S6 --> P2S7
    P1S7 --> S8
    P2S7 --> S8
```
