# Backend — Flowable API and AI draft endpoint

## What exists

- Spring Boot 3 / Java 21 Maven application.
- Flowable process deployment, tenant-scoped process-definition listing, instance start/status, assigned-task listing and task completion.
- OAuth2 Resource Server JWT validation and `tenant_id` claim extraction.
- Deployment is restricted to `SCOPE_process:write`; all endpoints require an authenticated bearer token.
- Flowable access is filtered by the verified tenant claim. A client-supplied tenant header is not used.
- Instance status is visible only to its initiator or a user assigned to one of its active/historic tasks, within the same tenant.
- Explicit request validation and `application/problem+json` error responses for expected validation, access-resource and Flowable errors.
- Unit test for tenant/subject claim handling and an optional PostgreSQL Testcontainers flow test.

## Limits

This is not a finished production platform. The repository includes a local Keycloak realm/client configuration, but it has not been run end-to-end in the current environment and contains no pre-created users. Production identity configuration, group/candidate task assignment, file upload/storage, configured SLA rules, CI/CD, Helm and customer-specific process rules are not included. Dynamic forms are built from form metadata stored in BPMN documentation; they do not provide file upload.

The stage 6 analytics API is available at `GET /api/v1/analytics/processes?days=30` and its CSV counterpart at `/api/v1/analytics/processes.csv`. It uses tenant-scoped Flowable history and reports completed user-task counts plus average, median and maximum durations. SLA compliance is intentionally not inferred because no business targets have been configured.

Stage 7 adds container and delivery assets: `Dockerfile`, the root `docker-compose.yaml`, a Jenkins pipeline, a Helm chart and a k6 health smoke test. The container profile uses OpenRouter by default through `AI_BASE_URL`, `AI_MODEL` and `AI_API_KEY`; it does not start or require Ollama. Helm secrets must be supplied through a protected values file or an external secret manager.

The supplied BPMN file is a synthetic technical example only and does not describe a verified customer process.

## Requirements

- JDK 21
- Maven 3.9+
- Docker access, if you want to run the PostgreSQL/Testcontainers integration test; H2 integration tests run without Docker
- A Keycloak issuer that validates bearer tokens with a `tenant_id` claim; deploy tokens also need the `process:write` scope

The project targets Java 21. The latest full Maven run compiled with Java 21 and completed 15 tests with no failures, errors or skips, including H2 and PostgreSQL Testcontainers integration tests. A temporary ACL was used for Docker socket access and automatically removed after the test command.

## Start local PostgreSQL

From the project root, enter `software/backend/`:

```sh
cd software/backend
export DB_PASSWORD='choose-a-local-only-password'
docker compose up -d postgres
```

Both Compose and Spring Boot require `DB_PASSWORD` from the environment; no shared default password is provided. Use a disposable local-only value for development and never commit it.

## Configure identity provider

Set `KEYCLOAK_ISSUER_URI` to the realm issuer URL, for example:

```text
http://localhost:8081/realms/process-platform
```

The JWT must contain:

- `sub`: stable user subject used to match Flowable task assignees;
- `tenant_id`: tenant identifier used to scope all process/task queries;
- `scope` containing `process:write` for BPMN deployment.

Configure these claims/scopes in Keycloak and verify the signed tokens before using the service. Missing `tenant_id` is rejected. Do not send tenant selection as a request header.

For local development, `compose.keycloak.yaml` imports `keycloak/realm-process-platform.json` with the `process-platform-web` public PKCE client, a `tenant_id` token mapper and the `process:write` realm role. Start it from `software/backend/` after setting a disposable local admin password:

```sh
export KEYCLOAK_ADMIN_PASSWORD='choose-a-local-only-password'
docker compose -f compose.keycloak.yaml up -d
```

The realm is available at `http://localhost:8081/realms/process-platform`. Create a test user in the Keycloak admin console, set the user attribute `tenant_id` (for example `demo`), and assign the realm role `process:write` if that user should publish or request AI drafts. The realm configuration is for local development only; no test-user password or production secret is committed.

## Run and test

```sh
cd software/backend
mvn test
mvn spring-boot:run
```

Set `DB_URL`, `DB_USERNAME`, `DB_PASSWORD` and `KEYCLOAK_ISSUER_URI` as needed. The OpenAPI contract is in [`../contracts/openapi.yaml`](../contracts/openapi.yaml).

## API outline

- `GET /api/v1/process-definitions`
- `POST /api/v1/process-definitions` — requires `process:write`
- `POST /api/v1/process-definitions/{processKey}/instances`
- `GET /api/v1/tasks?page=0&size=20`
- `POST /api/v1/tasks/{taskId}/complete`
- `GET /api/v1/process-instances/{instanceId}`
- `POST /api/v1/ai/process-drafts` — requires `process:write`; returns validated DSL and BPMN draft

The first task implementation only exposes tasks assigned directly to the JWT subject. Group tasks and delegation are future work. Task listing supports bounded page/size parameters.

## Frontend

The stage 4 React application is in [`../../software/frontend/`](../../software/frontend/) with local startup and configuration instructions in its README.

## AI process drafts (stage 5)

The authenticated `POST /api/v1/ai/process-drafts` endpoint accepts a natural-language description and returns a JSON DSL draft, BPMN XML and review warnings. It requires `SCOPE_process:write`. The endpoint validates the DSL against the Draft 2020-12 schema and semantic graph rules, then makes at most one corrective retry when the provider output fails validation. It does not publish or persist the generated process.

By default the backend expects an OpenAI-compatible Ollama endpoint at `http://localhost:11434/v1` and model `qwen2.5:7b`. Ollama does not have to run in the same VM as the backend: for GPU inference, it can run on the host OS while the backend and database run in a VM. Set `AI_BASE_URL` to an address reachable from the VM, such as `http://10.0.2.2:11434/v1` for a typical VirtualBox NAT host gateway, or the host's private LAN address when using bridged networking. Verify the actual address from the VM; `localhost` inside a VM refers to that VM, not the host.

On the host, configure Ollama to listen on an interface reachable by the VM (for example `OLLAMA_HOST=0.0.0.0:11434`) and allow TCP port 11434 only on the private host/VM network in the host firewall. Do not expose the unauthenticated Ollama port to public networks. If the VM uses NAT, host-gateway routing must be enabled and may differ by hypervisor. `host.docker.internal` is only suitable when the backend itself runs in a container and that hostname is configured for the container.

Configure the backend VM before starting Spring Boot:

```sh
export AI_BASE_URL=http://10.0.2.2:11434/v1
export AI_MODEL=qwen2.5:7b
```

Pull the selected model on the host, then verify connectivity from the VM with `curl http://<host-address>:11434/api/tags`. In this VM, `qwen2.5:1.5b` Q4_K_M was used for a technical run after adding a compact valid DSL example to the prompt: all three synthetic scenarios passed schema/semantic validation and produced BPMN drafts. These results only describe that specific small CPU-available model and synthetic prompts; evaluate the model you intend to use on the GPU host separately.

To run Ollama in the same environment as the backend, start Ollama locally and pull the configured model:

```sh
ollama pull qwen2.5:7b
ollama serve
```

Configure another compatible endpoint using `AI_BASE_URL`, `AI_MODEL`, and optionally `AI_API_KEY`. Credentials belong in environment variables, not source control. The configured provider receives the process description. Use synthetic or approved, anonymized text; do not send confidential or personal data without authorization.

For a free hosted provider, Groq can be used without running Ollama locally. Create a key in the [Groq Console](https://console.groq.com/keys), then start the backend with:

```bash
export AI_BASE_URL=https://api.groq.com/openai/v1
export AI_API_KEY=your_groq_api_key
export AI_MODEL=llama-3.3-70b-versatile
```

The free quota is limited and can change, so it is suitable for occasional demonstrations rather than production workloads. Never commit `AI_API_KEY`; revoke the key if it is exposed.

OpenRouter can be used in the same way with its OpenAI-compatible endpoint. The `openrouter/free` router chooses an available free model, so the selected model and response quality can change:

```bash
export AI_BASE_URL=https://openrouter.ai/api/v1
export AI_API_KEY=sk-or-v1_your_key
export AI_MODEL=openrouter/free
```

The key was smoke-tested against the endpoint without storing it in this repository. OpenRouter accepted authentication and returned a model response; free models may spend the small output budget on reasoning, so the backend's normal 120-second timeout is intentional.

Generated user tasks retain role and form-field metadata as BPMN documentation. User/group assignment is not integrated yet; review the warnings and configure assignments before live execution. Gateway conditions are limited to a basic comparison expression subset to prevent generated expression-language code from being executed. See the [AI evaluation protocol](../project/docs/ai-evaluation.md) for measured results and remaining scenarios.
