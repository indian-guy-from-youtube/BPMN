export interface FormField {
  id: string
  label: string
  type: 'string' | 'number' | 'integer' | 'boolean' | 'date' | 'file'
  required: boolean
  minLength?: number
  maxLength?: number
  minimum?: number
  maximum?: number
  options: Array<string | number | boolean>
}

export interface ProcessDefinition {
  id: string
  key: string
  name: string
  version: number
  tenantId: string
  startFormFields: FormField[]
}

export interface ProcessInstance {
  id: string
  processDefinitionKey: string
  businessKey?: string
  tenantId: string
  status: 'RUNNING' | 'COMPLETED'
}

export interface ProcessTask {
  id: string
  name: string
  processInstanceId: string
  assignee: string
  createdAt?: string
  formFields: FormField[]
}

export interface TaskPage {
  page: number
  size: number
  hasNext: boolean
  items: ProcessTask[]
}

export interface ProcessDraft {
  dsl: {
    process: { key: string; name: string; version: number }
    [key: string]: unknown
  }
  bpmnXml: string
  warnings: string[]
}

export interface TaskAnalytics {
  processDefinitionKey: string
  taskDefinitionKey: string
  taskName: string
  completedCount: number
  averageDurationSeconds: number
  medianDurationSeconds: number
  maxDurationSeconds: number
}

export interface ProcessAnalytics {
  generatedAt: string
  from: string
  to: string
  tasks: TaskAnalytics[]
}

interface ApiProblem {
  detail?: string
  title?: string
}

const apiBaseUrl = import.meta.env.VITE_API_BASE_URL ?? ''

async function request<T>(token: string, path: string, init?: RequestInit): Promise<T> {
  const response = await fetch(`${apiBaseUrl}${path}`, {
    ...init,
    headers: {
      Authorization: `Bearer ${token}`,
      ...(init?.body ? { 'Content-Type': 'application/json' } : {}),
      ...init?.headers,
    },
  })

  if (!response.ok) {
    let message = `Ошибка API (${response.status})`
    try {
      const problem = (await response.json()) as ApiProblem
      message = problem.detail || problem.title || message
    } catch {
      // Some HTTP errors have no response body.
    }
    throw new Error(message)
  }

  if (response.status === 204) return undefined as T
  return (await response.json()) as T
}

export const api = {
  listDefinitions: (token: string) =>
    request<ProcessDefinition[]>(token, '/api/v1/process-definitions'),

  listTasks: (token: string, page = 0, size = 20) =>
    request<TaskPage>(token, `/api/v1/tasks?page=${page}&size=${size}`),

  deployDefinition: (token: string, body: { processKey: string; name: string; bpmnXml: string }) =>
    request<ProcessDefinition>(token, '/api/v1/process-definitions', {
      method: 'POST',
      body: JSON.stringify(body),
    }),

  generateProcessDraft: (token: string, description: string) =>
    request<ProcessDraft>(token, '/api/v1/ai/process-drafts', {
      method: 'POST',
      body: JSON.stringify({ description }),
    }),

  startInstance: (
    token: string,
    processKey: string,
    body: { businessKey?: string; variables: Record<string, unknown> },
  ) =>
    request<ProcessInstance>(
      token,
      `/api/v1/process-definitions/${encodeURIComponent(processKey)}/instances`,
      { method: 'POST', body: JSON.stringify(body) },
    ),

  completeTask: (token: string, taskId: string, variables: Record<string, unknown>) =>
    request<void>(token, `/api/v1/tasks/${encodeURIComponent(taskId)}/complete`, {
      method: 'POST',
      body: JSON.stringify({ variables }),
    }),

  getInstance: (token: string, instanceId: string) =>
    request<ProcessInstance>(
      token,
      `/api/v1/process-instances/${encodeURIComponent(instanceId)}`,
    ),

  getAnalytics: (token: string, days = 30) =>
    request<ProcessAnalytics>(token, `/api/v1/analytics/processes?days=${days}`),
}
