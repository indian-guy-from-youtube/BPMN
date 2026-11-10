# Frontend

React + TypeScript интерфейс этапа 4: каталог опубликованных процессов, редактор BPMN 2.0, запуск экземпляров, Inbox назначенных задач и просмотр состояния экземпляра.

## Запуск в разработке

Требования: Node.js 20.19+ и npm 10+.

```sh
cd software/frontend
npm install
npm run dev
```

В общей папке VirtualBox/SMB, где создание npm symlink запрещено, используйте `npm install --bin-links=false`. Dev server проксирует `/api` на `http://localhost:8080`. Для другого адреса скопируйте `.env.example` в `.env.local` и задайте `VITE_BACKEND_ORIGIN`. Если backend имеет собственный публичный URL, задайте `VITE_API_BASE_URL`; запросы тогда пойдут напрямую на него.

```sh
npm run build
npm run lint
```

## Подключение

- При заданных `VITE_OIDC_AUTHORITY` и `VITE_OIDC_CLIENT_ID` вход выполняется через OIDC Authorization Code + PKCE. Access token хранится только в памяти вкладки; состояние PKCE — в `sessionStorage`.
- Ручной ввод access token сохранён только для локальной отладки. Он хранится только в памяти вкладки и не записывается в `localStorage`.
- Для API нужны claims `sub` и `tenant_id`; публикация BPMN дополнительно требует scope `process:write`.
- Настройки локального Keycloak и пример realm находятся в [backend README](../../documents/backend/README.md). Realm-файл содержит клиент и role/claim mapping, но не тестовых пользователей.
- BPMN-редактор поддерживает импорт/экспорт XML и публикацию, но стартовая диаграмма — только синтетический пример. Palette ограничена элементами, поддержанными текущей моделью приложения.
- Поля запуска и выполнения задач отображаются из form metadata, встроенной в BPMN. Поддерживаются строковые, числовые, целочисленные, date, boolean и enum-поля; file-поле можно показать, но загрузки и хранения файлов нет.
- Inbox показывает только задачи, назначенные текущему субъекту; поиск фильтрует текущую загруженную страницу. Групповые задачи и делегирование отсутствуют.
- PWA cache precaches app shell вместе с основными JS/CSS assets; API-ответы не кэшируются. Precache проверен в production preview, полная offline-навигация не подтверждена. Экран «Аналитика» загружает tenant-scoped исторические длительности из backend; SLA не показывается без согласованных нормативов.

AI draft UI доступен в редакторе. Backend AI endpoint и настройка Ollama на основном GPU-хосте с подключением к backend VM через `AI_BASE_URL` описаны в [backend README](../../documents/backend/README.md); до настройки провайдера генерация вернёт явную ошибку, а не фиктивный результат.

API-контракт находится в [`../../documents/contracts/openapi.yaml`](../../documents/contracts/openapi.yaml), backend — в [`../backend/`](../backend/).
