# Разделение работ между программистами

Сначала вместе фиксируете требования и контракты. Затем работаете параллельно в своих зонах; стрелки между зонами показывают, какой результат один участник передаёт другому. В конце вместе интегрируете и проверяете систему.

```mermaid
flowchart TB
    classDef shared fill:#ecfdf5,stroke:#10b981,stroke-width:2px,color:#065f46;
    classDef p1 fill:#eff6ff,stroke:#2563eb,stroke-width:2px,color:#1e3a8a;
    classDef p2 fill:#faf5ff,stroke:#9333ea,stroke-width:2px,color:#581c87;
    classDef handoff fill:#fff7ed,stroke:#f97316,stroke-width:2px,color:#7c2d12;

    Start["ВМЕСТЕ: требования, сценарии процессов<br/>и архитектурные договорённости"]:::shared
    Contract["ВМЕСТЕ фиксируете контракт:<br/>API, формат данных/DSL и правила интеграции"]:::handoff
    Start --> Contract

    subgraph Programmer1["ПРОГРАММИСТ 1 — сервер и запуск процессов"]
        direction TB
        P1Backend["Разрабатывает backend REST API<br/>и подключает PostgreSQL"]:::p1
        P1Security["Настраивает Keycloak, роли<br/>и разделение данных организаций"]:::p1
        P1Flowable["Подключает Flowable:<br/>публикация процессов, запуск экземпляров,<br/>задачи согласования, возврат/отклонение"]:::p1
        P1Analytics["Готовит серверные данные аналитики:<br/>история шагов, длительность и SLA"]:::p1
        P1Deploy["Настраивает backend Docker,<br/>Kubernetes/Helm, CI/CD и нагрузочные тесты"]:::p1

        P1Backend --> P1Security --> P1Flowable
        P1Flowable --> P1Analytics
        P1Backend --> P1Deploy
    end

    subgraph Programmer2["ПРОГРАММИСТ 2 — интерфейс и создание схем"]
        direction TB
        P2Editor["Создаёт веб-интерфейс аналитика:<br/>BPMN-редактор bpmn-js"]:::p2
        P2AI["Создаёт AI-генерацию:<br/>текст → JSON DSL → проверка/исправление<br/>→ BPMN-схема"]:::p2
        P2Forms["Создаёт динамические формы<br/>и кабинет задач сотрудника (Inbox/PWA)"]:::p2
        P2Dashboard["Создаёт дашборд:<br/>SLA, карта задержек и экспорт"]:::p2
        P2Deploy["Собирает и упаковывает<br/>frontend-приложение"]:::p2
    end

    Contract --> P1Backend
    Contract --> P2Editor

    ApiHandoff["ПРОГРАММИСТ 1 → 2:<br/>готовые API и описание запросов/ответов"]:::handoff
    DiagramHandoff["ПРОГРАММИСТ 2 → 1:<br/>проверенная BPMN-схема для публикации<br/>и запуска в Flowable"]:::handoff
    AnalyticsHandoff["ПРОГРАММИСТ 1 → 2:<br/>API с данными истории и SLA<br/>для отображения в дашборде"]:::handoff

    P1Backend --> ApiHandoff --> P2Editor
    ApiHandoff --> P2Forms
    ApiHandoff --> P2AI
    P2AI --> DiagramHandoff --> P1Flowable
    P1Analytics --> AnalyticsHandoff --> P2Dashboard

    Integration["ВМЕСТЕ проверяете полный сценарий:<br/>создать процесс → опубликовать → запустить<br/>→ согласовать → увидеть аналитику"]:::shared
    Pilot["ВМЕСТЕ: пилот, замеры эффекта,<br/>диплом, презентация и демонстрация"]:::shared

    P1Deploy --> Integration
    P2Deploy --> Integration
    Integration --> Pilot
```

## Как читать разделение

- **Синие блоки** — работа программиста 1: сервер, безопасность, движок процессов, серверная аналитика и развёртывание backend.
- **Фиолетовые блоки** — работа программиста 2: интерфейс, AI-моделирование, формы, кабинет задач, дашборд и сборка frontend.
- **Зелёные блоки** — делаете вместе.
- **Оранжевые блоки** — передача результата между вами. Программист 1 предоставляет API; программист 2 передаёт готовую BPMN-схему; программист 1 предоставляет данные аналитики для дашборда.

Главная граница такая: программист 2 создаёт и редактирует схему процесса, а программист 1 принимает её через согласованный API и исполняет с помощью Flowable. Оба вместе заранее договариваются о формате обмена, затем интегрируют и проверяют систему.
