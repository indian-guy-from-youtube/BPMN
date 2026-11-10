import { useCallback, useEffect, useMemo, useRef, useState, type ChangeEvent, type FormEvent, type ReactNode } from 'react'
import {
  Activity,
  ArrowDownToLine,
  ArrowLeft,
  ArrowRight,
  Bell,
  Check,
  CheckCircle2,
  ChevronDown,
  CircleHelp,
  Clock3,
  FileCode2,
  GitBranch,
  LayoutDashboard,
  ListTodo,
  LockKeyhole,
  LogOut,
  Menu,
  MoreHorizontal,
  Play,
  Plus,
  RefreshCw,
  Search,
  Settings2,
  ShieldCheck,
  Workflow,
  X,
} from 'lucide-react'
import BpmnEditor, { type BpmnEditorHandle } from './BpmnEditor'
import { api, type FormField, type ProcessAnalytics, type ProcessDefinition, type ProcessInstance, type ProcessTask, type TaskPage } from './api'
import { createOidcManager } from './oidc'
import './App.css'

type Screen = 'overview' | 'processes' | 'modeler' | 'tasks' | 'instances' | 'analytics'
type FormValue = string | number | boolean

const navigation: Array<{ id: Screen; label: string; icon: typeof LayoutDashboard }> = [
  { id: 'overview', label: 'Обзор', icon: LayoutDashboard },
  { id: 'processes', label: 'Процессы', icon: GitBranch },
  { id: 'modeler', label: 'Моделирование', icon: Workflow },
  { id: 'tasks', label: 'Мои задачи', icon: ListTodo },
  { id: 'instances', label: 'Экземпляры', icon: Activity },
  { id: 'analytics', label: 'Аналитика', icon: Clock3 },
]

const screenTitles: Record<Screen, { title: string; description: string }> = {
  overview: { title: 'Рабочее пространство', description: 'Обзор процессов и текущих задач' },
  processes: { title: 'Процессы', description: 'Опубликованные определения и запуск процесса' },
  modeler: { title: 'Моделирование', description: 'Создание и публикация BPMN 2.0 диаграмм' },
  tasks: { title: 'Мои задачи', description: 'Задачи, назначенные текущему пользователю' },
  instances: { title: 'Экземпляры', description: 'Проверка состояния процесса по идентификатору' },
  analytics: { title: 'Аналитика', description: 'Длительность шагов и потенциальные узкие места' },
}

function parseVariables(value: string): Record<string, unknown> {
  const parsed: unknown = JSON.parse(value)
  if (!parsed || typeof parsed !== 'object' || Array.isArray(parsed)) {
    throw new Error('Переменные должны быть JSON-объектом, например {"comment":"Согласовано"}.')
  }
  if (Object.keys(parsed).length > 100) {
    throw new Error('Можно передать не более 100 переменных.')
  }
  return parsed as Record<string, unknown>
}

function collectFormVariables(fields: FormField[], values: Record<string, FormValue>): Record<string, unknown> {
  const variables: Record<string, unknown> = {}
  for (const field of fields) {
    const value = values[field.id]
    if (field.type === 'boolean') {
      variables[field.id] = value === true
      continue
    }
    if (value === undefined || value === '') {
      if (field.required) throw new Error(`Заполните обязательное поле «${field.label}».`)
      continue
    }
    if (field.type === 'number' || field.type === 'integer') {
      const numberValue = Number(value)
      if (!Number.isFinite(numberValue) || (field.type === 'integer' && !Number.isInteger(numberValue))) {
        throw new Error(`Поле «${field.label}» должно содержать ${field.type === 'integer' ? 'целое число' : 'число'}.`)
      }
      if (field.minimum !== undefined && numberValue < field.minimum) {
        throw new Error(`Минимальное значение поля «${field.label}»: ${field.minimum}.`)
      }
      if (field.maximum !== undefined && numberValue > field.maximum) {
        throw new Error(`Максимальное значение поля «${field.label}»: ${field.maximum}.`)
      }
      variables[field.id] = numberValue
      continue
    }
    if (field.type === 'file') {
      throw new Error(`Поле «${field.label}» требует файлового хранилища, которое не входит в эту версию.`)
    }
    if (typeof value !== 'string') {
      throw new Error(`Проверьте значение поля «${field.label}».`)
    }
    if (field.minLength !== undefined && value.length < field.minLength) {
      throw new Error(`Минимальная длина поля «${field.label}»: ${field.minLength}.`)
    }
    if (field.maxLength !== undefined && value.length > field.maxLength) {
      throw new Error(`Максимальная длина поля «${field.label}»: ${field.maxLength}.`)
    }
    variables[field.id] = value
  }
  return variables
}

function formatDate(value?: string) {
  if (!value) return '—'
  const date = new Date(value)
  return Number.isNaN(date.getTime())
    ? '—'
    : new Intl.DateTimeFormat('ru-RU', { dateStyle: 'medium', timeStyle: 'short' }).format(date)
}

function App() {
  const [screen, setScreen] = useState<Screen>('overview')
  const [token, setToken] = useState('')
  const [tokenDraft, setTokenDraft] = useState('')
  const [showConnect, setShowConnect] = useState(true)
  const [definitions, setDefinitions] = useState<ProcessDefinition[]>([])
  const [taskPage, setTaskPage] = useState<TaskPage | null>(null)
  const [taskPageIndex, setTaskPageIndex] = useState(0)
  const [error, setError] = useState('')
  const [notice, setNotice] = useState('')
  const [busy, setBusy] = useState(false)
  const [search, setSearch] = useState('')
  const [selectedDefinition, setSelectedDefinition] = useState<ProcessDefinition | null>(null)
  const [startBusinessKey, setStartBusinessKey] = useState('')
  const [startVariables, setStartVariables] = useState('{\n  \n}')
  const [startFormValues, setStartFormValues] = useState<Record<string, FormValue>>({})
  const [selectedTask, setSelectedTask] = useState<ProcessTask | null>(null)
  const [taskVariables, setTaskVariables] = useState('{\n  \n}')
  const [taskFormValues, setTaskFormValues] = useState<Record<string, FormValue>>({})
  const [instanceId, setInstanceId] = useState('')
  const [instance, setInstance] = useState<ProcessInstance | null>(null)
  const [deployKey, setDeployKey] = useState('')
  const [deployName, setDeployName] = useState('')
  const [aiDescription, setAiDescription] = useState('')
  const [aiBusy, setAiBusy] = useState(false)
  const [draftWarnings, setDraftWarnings] = useState<string[]>([])
  const [dslPreview, setDslPreview] = useState('')
  const [editorMessage, setEditorMessage] = useState('')
  const [mobileMenuOpen, setMobileMenuOpen] = useState(false)
  const editorRef = useRef<BpmnEditorHandle>(null)
  const uploadRef = useRef<HTMLInputElement>(null)
  const oidcCallbackHandled = useRef(false)
  const oidcManager = useMemo(() => createOidcManager(), [])

  const notifyEditor = useCallback((message: string) => setEditorMessage(message), [])

  const refreshData = useCallback(async (accessToken: string, page = taskPageIndex) => {
    const [nextDefinitions, nextTasks] = await Promise.all([
      api.listDefinitions(accessToken),
      api.listTasks(accessToken, page, 20),
    ])
    setDefinitions(nextDefinitions)
    setTaskPage(nextTasks)
    setTaskPageIndex(page)
  }, [taskPageIndex])
  const refreshDataRef = useRef(refreshData)
  useEffect(() => {
    refreshDataRef.current = refreshData
  }, [refreshData])

  useEffect(() => {
    if (!oidcManager) return
    const callback = window.location.pathname === '/auth/callback'

    if (callback) {
      if (oidcCallbackHandled.current) return
      oidcCallbackHandled.current = true
      void oidcManager.signinCallback()
        .then(async (user) => {
          window.history.replaceState({}, document.title, '/')
          if (!user?.access_token || user.expired) return
          await refreshDataRef.current(user.access_token, 0)
          setToken(user.access_token)
          setShowConnect(false)
          setNotice('Вход через OIDC выполнен.')
        })
        .catch((reason: unknown) => {
          setError(reason instanceof Error ? reason.message : 'Не удалось завершить вход OIDC.')
        })
    } else {
      void oidcManager.getUser()
        .then(async (user) => {
          if (!user || user.expired) return
          await refreshDataRef.current(user.access_token, 0)
          setToken(user.access_token)
          setShowConnect(false)
        })
        .catch((reason: unknown) => {
          setError(reason instanceof Error ? reason.message : 'Не удалось восстановить OIDC-сессию.')
        })
    }
  }, [oidcManager])

  const connect = async (event: FormEvent<HTMLFormElement>) => {
    event.preventDefault()
    const candidate = tokenDraft.trim()
    if (!candidate) {
      setError('Вставьте access token, выданный вашим Keycloak.')
      return
    }
    setBusy(true)
    setError('')
    try {
      await refreshData(candidate, 0)
      setToken(candidate)
      setShowConnect(false)
      setTokenDraft('')
      setNotice('Подключение к API выполнено.')
    } catch (reason) {
      setError(reason instanceof Error ? reason.message : 'Не удалось подключиться к API.')
    } finally {
      setBusy(false)
    }
  }

  const disconnect = () => {
    if (oidcManager) {
      void oidcManager.getUser()
        .then((user) => user ? oidcManager.signoutRedirect() : oidcManager.removeUser())
        .catch((reason: unknown) => {
          setError(reason instanceof Error ? reason.message : 'Не удалось завершить OIDC-сессию.')
        })
    }
    setToken('')
    setDefinitions([])
    setTaskPage(null)
    setInstance(null)
    setShowConnect(true)
    setNotice('Сессия завершена. Access token не сохранялся.')
  }

  const openDefinition = (definition: ProcessDefinition) => {
    setStartFormValues({})
    setSelectedDefinition(definition)
  }

  const openTask = (task: ProcessTask) => {
    setTaskFormValues({})
    setSelectedTask(task)
  }

  const reload = async () => {
    if (!token) {
      setShowConnect(true)
      return
    }
    setBusy(true)
    setError('')
    try {
      await refreshData(token)
      setNotice('Данные обновлены.')
    } catch (reason) {
      setError(reason instanceof Error ? reason.message : 'Не удалось обновить данные.')
    } finally {
      setBusy(false)
    }
  }

  const deploy = async (event: FormEvent<HTMLFormElement>) => {
    event.preventDefault()
    if (!token || !editorRef.current) return
    setBusy(true)
    setError('')
    try {
      const bpmnXml = await editorRef.current.exportXml()
      const definition = await api.deployDefinition(token, {
        processKey: deployKey.trim(),
        name: deployName.trim(),
        bpmnXml,
      })
      await refreshData(token)
      setNotice(`Процесс «${definition.name}» опубликован, версия ${definition.version}.`)
    } catch (reason) {
      setError(reason instanceof Error ? reason.message : 'Не удалось опубликовать диаграмму.')
    } finally {
      setBusy(false)
    }
  }

  const generateDraft = async (event: FormEvent<HTMLFormElement>) => {
    event.preventDefault()
    if (!token) {
      setShowConnect(true)
      return
    }
    if (!editorRef.current) {
      setError('Сначала откройте редактор BPMN.')
      return
    }
    setAiBusy(true)
    setError('')
    setNotice('')
    setDraftWarnings([])
    try {
      const draft = await api.generateProcessDraft(token, aiDescription.trim())
      await editorRef.current.importXml(draft.bpmnXml)
      setDeployKey(draft.dsl.process.key)
      setDeployName(draft.dsl.process.name)
      setDraftWarnings(draft.warnings)
      setDslPreview(JSON.stringify(draft.dsl, null, 2))
      setNotice('AI создал проверенный черновик. Проверьте BPMN-схему и предупреждения перед публикацией.')
    } catch (reason) {
      setError(reason instanceof Error ? reason.message : 'Не удалось сгенерировать черновик.')
    } finally {
      setAiBusy(false)
    }
  }

  const startProcess = async (event: FormEvent<HTMLFormElement>) => {
    event.preventDefault()
    if (!token || !selectedDefinition) return
    setBusy(true)
    setError('')
    try {
      const started = await api.startInstance(token, selectedDefinition.key, {
        businessKey: startBusinessKey.trim() || undefined,
        variables: selectedDefinition.startFormFields.length
          ? collectFormVariables(selectedDefinition.startFormFields, startFormValues)
          : parseVariables(startVariables),
      })
      setSelectedDefinition(null)
      setStartBusinessKey('')
      setStartVariables('{\n  \n}')
      setStartFormValues({})
      setInstance(started)
      setInstanceId(started.id)
      setScreen('instances')
      await refreshData(token)
      setNotice(`Процесс запущен. Идентификатор: ${started.id}`)
    } catch (reason) {
      setError(reason instanceof Error ? reason.message : 'Не удалось запустить процесс.')
    } finally {
      setBusy(false)
    }
  }

  const completeTask = async (event: FormEvent<HTMLFormElement>) => {
    event.preventDefault()
    if (!token || !selectedTask) return
    setBusy(true)
    setError('')
    try {
      await api.completeTask(token, selectedTask.id, selectedTask.formFields.length
        ? collectFormVariables(selectedTask.formFields, taskFormValues)
        : parseVariables(taskVariables))
      setSelectedTask(null)
      await refreshData(token)
      setNotice('Задача выполнена.')
    } catch (reason) {
      setError(reason instanceof Error ? reason.message : 'Не удалось выполнить задачу.')
    } finally {
      setBusy(false)
    }
  }

  const findInstance = async (event: FormEvent<HTMLFormElement>) => {
    event.preventDefault()
    if (!token || !instanceId.trim()) return
    setBusy(true)
    setError('')
    setInstance(null)
    try {
      setInstance(await api.getInstance(token, instanceId.trim()))
    } catch (reason) {
      setError(reason instanceof Error ? reason.message : 'Не удалось найти экземпляр.')
    } finally {
      setBusy(false)
    }
  }

  const importFile = async (event: ChangeEvent<HTMLInputElement>) => {
    const file = event.target.files?.[0]
    if (!file || !editorRef.current) return
    setError('')
    try {
      await editorRef.current.importXml(await file.text())
      setNotice(`Файл ${file.name} открыт в редакторе. Проверьте диаграмму перед публикацией.`)
    } catch (reason) {
      setError(reason instanceof Error ? reason.message : 'Не удалось прочитать BPMN XML.')
    } finally {
      event.target.value = ''
    }
  }

  const visibleDefinitions = useMemo(() => {
    const query = search.trim().toLocaleLowerCase('ru')
    if (!query) return definitions
    return definitions.filter((item) =>
      `${item.name} ${item.key}`.toLocaleLowerCase('ru').includes(query),
    )
  }, [definitions, search])

  const pageInfo = screenTitles[screen]

  const goTo = (nextScreen: Screen) => {
    setScreen(nextScreen)
    setMobileMenuOpen(false)
    setError('')
  }

  return (
    <div className="app-shell">
      <aside className={`sidebar ${mobileMenuOpen ? 'sidebar-open' : ''}`}>
        <div className="brand">
          <div className="brand-mark"><Workflow size={21} strokeWidth={2.2} /></div>
          <div className="brand-copy"><span>Flowspace</span><small>PROCESS PLATFORM</small></div>
          <button className="icon-button mobile-close" onClick={() => setMobileMenuOpen(false)} aria-label="Закрыть меню"><X size={18} /></button>
        </div>

        <div className="workspace-switch">
          <div className="workspace-avatar">P</div>
          <div className="workspace-copy"><strong>Process Platform</strong><span>Рабочее пространство</span></div>
          <ChevronDown size={16} className="muted-icon" />
        </div>

        <div className="nav-label">РАБОЧЕЕ ПРОСТРАНСТВО</div>
        <nav className="main-nav" aria-label="Основная навигация">
          {navigation.map(({ id, label, icon: Icon }) => (
            <button key={id} className={`nav-item ${screen === id ? 'nav-item-active' : ''}`} onClick={() => goTo(id)}>
              <Icon size={18} strokeWidth={1.8} /><span>{label}</span>
              {id === 'tasks' && (taskPage?.items.length ?? 0) > 0 && <span className="nav-count">{taskPage?.items.length}</span>}
            </button>
          ))}
        </nav>

        <div className="sidebar-bottom">
          <div className="connection-card">
            <span className={`connection-dot ${token ? 'connection-dot-online' : ''}`} />
            <div><strong>{token ? 'API подключён' : 'Нет подключения'}</strong><span>{token ? 'Данные доступны' : 'Нужен access token'}</span></div>
            <button className="icon-button" title="Настройки подключения" onClick={() => setShowConnect(true)}><Settings2 size={16} /></button>
          </div>
          <button className="nav-item support-item" onClick={() => setNotice('Уточните адрес API и параметры Keycloak у администратора проекта.')}><CircleHelp size={18} /><span>Помощь</span></button>
          {token && <button className="nav-item logout-item" onClick={disconnect}><LogOut size={18} /><span>Отключиться</span></button>}
        </div>
      </aside>

      {mobileMenuOpen && <button className="mobile-backdrop" aria-label="Закрыть меню" onClick={() => setMobileMenuOpen(false)} />}

      <main className="main-area">
        <header className="topbar">
          <div className="topbar-left">
            <button className="icon-button mobile-menu" onClick={() => setMobileMenuOpen(true)} aria-label="Открыть меню"><Menu size={20} /></button>
            <div className="breadcrumbs"><span>Платформа</span><span className="breadcrumb-separator">/</span><strong>{pageInfo.title}</strong></div>
          </div>
          <div className="topbar-actions">
            <div className={`api-status ${token ? 'api-status-connected' : ''}`}><span />{token ? 'Подключено' : 'Ожидание API'}</div>
            <button className="icon-button notification-button" aria-label="Уведомления" onClick={() => setNotice('Новых системных уведомлений нет.')}><Bell size={18} /><i /></button>
            <div className="profile-chip"><div className="profile-avatar">НО</div><div><strong>Участник</strong><span>Демо-сессия</span></div><ChevronDown size={15} /></div>
          </div>
        </header>

        <div className="page-content">
          <div className="page-heading">
            <div><h1>{pageInfo.title}</h1><p>{pageInfo.description}</p></div>
            <div className="heading-actions">
              <button className="button button-secondary" onClick={reload} disabled={busy}><RefreshCw size={16} className={busy ? 'spin' : ''} />Обновить</button>
              <button className="button button-primary" onClick={() => goTo('modeler')}><Plus size={17} />Новый процесс</button>
            </div>
          </div>

          {(error || notice) && (
            <div className={`alert ${error ? 'alert-error' : 'alert-success'}`} role={error ? 'alert' : 'status'}>
              {error ? <CircleHelp size={18} /> : <CheckCircle2 size={18} />}
              <span>{error || notice}</span>
              <button className="icon-button" aria-label="Закрыть сообщение" onClick={() => { setError(''); setNotice('') }}><X size={16} /></button>
            </div>
          )}

          {screen === 'overview' && (
            <Overview
              connected={Boolean(token)}
              definitions={definitions}
              tasks={taskPage?.items ?? []}
              onConnect={() => setShowConnect(true)}
              onNavigate={goTo}
              onStart={openDefinition}
              onComplete={openTask}
            />
          )}
          {screen === 'processes' && (
            <Processes
              connected={Boolean(token)}
              definitions={visibleDefinitions}
              query={search}
              onQueryChange={setSearch}
              onStart={openDefinition}
              onModel={() => goTo('modeler')}
              onConnect={() => setShowConnect(true)}
            />
          )}
          {screen === 'modeler' && (
            <section className="panel modeler-panel">
              <form className="ai-draft-panel" onSubmit={generateDraft}>
                <div className="ai-draft-heading">
                  <div className="ai-badge">AI</div>
                  <div><h2>Создать черновик по описанию</h2><p>Модель вернёт DSL и BPMN. Ничего не публикуется без вашей проверки.</p></div>
                </div>
                <label className="field ai-description-field">
                  <span>Описание процесса <em>до 8 000 символов</em></span>
                  <textarea maxLength={8000} rows={3} value={aiDescription} onChange={(event) => setAiDescription(event.target.value)} placeholder="Опишите начало процесса, участников, шаги, условия принятия решения и результат…" required />
                  <small>Используйте тестовое/обезличенное описание. Текст будет отправлен AI-провайдеру, настроенному на backend.</small>
                </label>
                <div className="ai-draft-actions">
                  {!token && <span><LockKeyhole size={14} />Для AI-генерации нужен access token и право process:write.</span>}
                  <button className="button button-primary" type="submit" disabled={aiBusy || busy || !aiDescription.trim()}>
                    {aiBusy ? <RefreshCw size={15} className="spin" /> : <Workflow size={16} />}
                    {aiBusy ? 'Проверка и генерация…' : 'Сгенерировать черновик'}
                  </button>
                </div>
                {draftWarnings.length > 0 && <div className="draft-review"><div><ShieldCheck size={16} /><strong>Перед публикацией проверьте</strong></div><ul>{draftWarnings.map((warning) => <li key={warning}>{warning}</li>)}</ul></div>}
                {dslPreview && <details className="dsl-preview"><summary><FileCode2 size={14} />Показать сгенерированный JSON DSL</summary><pre>{dslPreview}</pre></details>}
              </form>
              <div className="panel-heading modeler-heading">
                <div><h2>Редактор BPMN</h2><p>Создайте схему или импортируйте BPMN 2.0 XML</p></div>
                <div className="modeler-toolbar">
                  <input ref={uploadRef} type="file" accept=".bpmn,.xml,application/xml,text/xml" hidden onChange={importFile} />
                  <button className="button button-secondary button-small" onClick={() => uploadRef.current?.click()}><ArrowDownToLine size={15} />Импорт XML</button>
                  <button className="button button-secondary button-small" onClick={async () => {
                    try {
                      const xml = await editorRef.current?.exportXml()
                      if (!xml) return
                      const url = URL.createObjectURL(new Blob([xml], { type: 'application/xml' }))
                      const link = document.createElement('a')
                      link.href = url
                      link.download = `${deployKey || 'process'}.bpmn`
                      link.click()
                      URL.revokeObjectURL(url)
                    } catch (reason) {
                      setError(reason instanceof Error ? reason.message : 'Не удалось сохранить BPMN.')
                    }
                  }}><ArrowDownToLine size={15} />Экспорт</button>
                  <button className="button button-secondary button-small" onClick={() => { void editorRef.current?.reset().catch((reason: unknown) => setError(reason instanceof Error ? reason.message : 'Не удалось сбросить диаграмму.')) }}><RefreshCw size={14} />Сбросить</button>
                </div>
              </div>
              <div className="editor-surface"><BpmnEditor ref={editorRef} onMessage={notifyEditor} /></div>
              <div className="editor-footer">
                <span><span className="live-dot" />Черновик · не опубликован</span>
                <span>Диаграмма BPMN 2.0</span>
              </div>
              {editorMessage && <div className="inline-hint"><CircleHelp size={15} />{editorMessage}</div>}
              <form className="deploy-form" onSubmit={deploy}>
                <div className="form-section-title"><div><h3>Публикация процесса</h3><p>После публикации диаграмма станет доступна для запуска в текущем tenant.</p></div><LockKeyhole size={18} /></div>
                <div className="form-grid">
                  <label className="field"><span>Ключ процесса</span><input value={deployKey} onChange={(event) => setDeployKey(event.target.value)} placeholder="Например, approvalRequest" pattern="[A-Za-z][A-Za-z0-9._-]{1,99}" required title="Латинская буква в начале; далее буквы, цифры, точка, дефис или подчёркивание" /><small>Латинская буква в начале, от 2 до 100 символов</small></label>
                  <label className="field"><span>Название процесса</span><input value={deployName} onChange={(event) => setDeployName(event.target.value)} placeholder="Согласование заявки" maxLength={200} required /></label>
                </div>
                <div className="deploy-actions">
                  <span><ShieldCheck size={16} />Для публикации нужен scope process:write</span>
                  <button className="button button-primary" type="submit" disabled={!token || busy}><Check size={16} />Опубликовать</button>
                </div>
                {!token && <p className="form-note">Подключите API, чтобы опубликовать процесс. Редактор доступен локально.</p>}
              </form>
            </section>
          )}
          {screen === 'tasks' && (
            <Tasks
              connected={Boolean(token)}
              page={taskPage}
              pageIndex={taskPageIndex}
              busy={busy}
              onComplete={openTask}
              onPageChange={async (page) => {
                if (!token) return setShowConnect(true)
                setBusy(true)
                setError('')
                try { await refreshData(token, page) } catch (reason) { setError(reason instanceof Error ? reason.message : 'Не удалось загрузить страницу.') } finally { setBusy(false) }
              }}
              onConnect={() => setShowConnect(true)}
            />
          )}
          {screen === 'instances' && (
            <section className="panel instance-panel">
              <div className="panel-heading"><div><h2>Поиск экземпляра</h2><p>Доступ предоставляется инициатору или участнику задачи в своём tenant.</p></div><div className="panel-heading-icon"><Activity size={19} /></div></div>
              <form className="instance-search" onSubmit={findInstance}>
                <label className="field"><span>Идентификатор экземпляра</span><div className="search-field"><Search size={17} /><input value={instanceId} onChange={(event) => setInstanceId(event.target.value)} placeholder="Вставьте ID процесса" required /></div></label>
                <button className="button button-primary" type="submit" disabled={!token || busy}><Search size={16} />Найти</button>
              </form>
              {!token && <ConnectHint onClick={() => setShowConnect(true)} />}
              {instance && <InstanceCard instance={instance} />}
              {token && !instance && <div className="empty-state"><div className="empty-icon"><Activity size={22} /></div><h3>Введите ID экземпляра</h3><p>Если у вас есть доступ к этому процессу, здесь отобразится его текущее состояние.</p></div>}
            </section>
          )}
          {screen === 'analytics' && <Analytics token={token} onConnect={() => setShowConnect(true)} />}
        </div>
        <footer className="app-footer"><span>Flowspace · BPMN Process Platform</span><span>Stage 4 · Process workspace</span></footer>
      </main>

      {showConnect && (
        <div className="modal-backdrop" role="presentation" onMouseDown={(event) => { if (event.target === event.currentTarget) setShowConnect(false) }}>
          <section className="modal connect-modal" role="dialog" aria-modal="true" aria-labelledby="connect-title">
            <button className="icon-button modal-close" aria-label="Закрыть" onClick={() => setShowConnect(false)}><X size={18} /></button>
            <div className="modal-icon"><LockKeyhole size={21} /></div>
            <h2 id="connect-title">Подключение к API</h2>
            <p className="modal-description">Введите access token, выданный настроенным Keycloak. Для этого backend требуются claims <code>sub</code> и <code>tenant_id</code>.</p>
            {error && <div className="connect-error" role="alert">{error}</div>}
            <form onSubmit={connect}>
              {oidcManager && <button className="button button-primary button-full" type="button" onClick={() => {
                void oidcManager.signinRedirect().catch((reason: unknown) => {
                  setError(reason instanceof Error ? reason.message : 'Не удалось начать вход OIDC.')
                })
              }}><LockKeyhole size={16} />Войти через Keycloak</button>}
              <label className="field"><span>Access token</span><input type="password" autoComplete="off" value={tokenDraft} onChange={(event) => { setTokenDraft(event.target.value); setError('') }} placeholder="eyJ…" /></label>
              <div className="security-note"><ShieldCheck size={16} /><span>OIDC-токен хранится в памяти вкладки; состояние PKCE — в sessionStorage. Вставленный вручную токен не сохраняется.</span></div>
              <button className="button button-primary button-full" type="submit" disabled={busy}>{busy ? <RefreshCw size={16} className="spin" /> : <ArrowRight size={16} />}{busy ? 'Проверка…' : 'Подключиться'}</button>
              <button className="text-button button-full" type="button" onClick={() => { setShowConnect(false); setNotice('Редактор доступен без API; для чтения и публикации процессов нужен действующий access token.') }}>Продолжить в автономном режиме</button>
            </form>
            <div className="modal-footnote">{oidcManager ? 'Вход выполняется через Authorization Code + PKCE. Ручной ввод токена оставлен для локальной отладки.' : 'Настройте VITE_OIDC_AUTHORITY и VITE_OIDC_CLIENT_ID для входа через Keycloak; ручной ввод токена доступен для локальной отладки.'}</div>
          </section>
        </div>
      )}

      {selectedDefinition && (
        <div className="modal-backdrop" role="presentation" onMouseDown={(event) => { if (event.target === event.currentTarget) setSelectedDefinition(null) }}>
          <section className="modal action-modal" role="dialog" aria-modal="true" aria-labelledby="start-title">
            <button className="icon-button modal-close" aria-label="Закрыть" onClick={() => setSelectedDefinition(null)}><X size={18} /></button>
            <div className="modal-icon modal-icon-green"><Play size={19} /></div>
            <h2 id="start-title">Запустить процесс</h2>
            <p className="modal-description"><strong>{selectedDefinition.name}</strong><br /><span className="mono-text">{selectedDefinition.key}</span> · версия {selectedDefinition.version}</p>
            <form onSubmit={startProcess}>
              <label className="field"><span>Бизнес-ключ <em>необязательно</em></span><input value={startBusinessKey} onChange={(event) => setStartBusinessKey(event.target.value)} maxLength={255} placeholder="Например, REQ-2026-001" /></label>
              {selectedDefinition.startFormFields.length
                ? <DynamicForm fields={selectedDefinition.startFormFields} values={startFormValues} onChange={setStartFormValues} />
                : <><JsonField label="Переменные процесса" value={startVariables} onChange={setStartVariables} /><div className="form-note">Для этой BPMN-диаграммы поля не заданы; передайте переменные как JSON.</div></>}
              <div className="modal-actions"><button className="button button-secondary" type="button" onClick={() => setSelectedDefinition(null)}>Отмена</button><button className="button button-primary" type="submit" disabled={busy}>{busy ? 'Запуск…' : 'Запустить процесс'}</button></div>
            </form>
          </section>
        </div>
      )}

      {selectedTask && (
        <div className="modal-backdrop" role="presentation" onMouseDown={(event) => { if (event.target === event.currentTarget) setSelectedTask(null) }}>
          <section className="modal action-modal" role="dialog" aria-modal="true" aria-labelledby="complete-title">
            <button className="icon-button modal-close" aria-label="Закрыть" onClick={() => setSelectedTask(null)}><X size={18} /></button>
            <div className="modal-icon modal-icon-green"><Check size={20} /></div>
            <h2 id="complete-title">Выполнить задачу</h2>
            <p className="modal-description"><strong>{selectedTask.name}</strong><br />Экземпляр <span className="mono-text">{selectedTask.processInstanceId}</span></p>
            <form onSubmit={completeTask}>
              {selectedTask.formFields.length
                ? <DynamicForm fields={selectedTask.formFields} values={taskFormValues} onChange={setTaskFormValues} />
                : <JsonField label="Переменные результата" value={taskVariables} onChange={setTaskVariables} />}
              <div className="form-note">Backend разрешит действие, только если задача назначена текущему пользователю.</div>
              <div className="modal-actions"><button className="button button-secondary" type="button" onClick={() => setSelectedTask(null)}>Отмена</button><button className="button button-primary" type="submit" disabled={busy}>{busy ? 'Сохранение…' : 'Подтвердить выполнение'}</button></div>
            </form>
          </section>
        </div>
      )}
    </div>
  )
}

function JsonField({ label, value, onChange }: { label: string; value: string; onChange: (value: string) => void }) {
  return <label className="field"><span>{label}</span><textarea className="json-input" value={value} onChange={(event) => onChange(event.target.value)} spellCheck={false} rows={5} /></label>
}

function DynamicForm({
  fields,
  values,
  onChange,
}: {
  fields: FormField[]
  values: Record<string, FormValue>
  onChange: (values: Record<string, FormValue>) => void
}) {
  const update = (id: string, value: FormValue) => onChange({ ...values, [id]: value })
  return <div className="dynamic-form">{fields.map((field) => {
    const value = values[field.id]
    const label = <span>{field.label}{field.required && <em>обязательно</em>}</span>
    if (field.type === 'file') {
      return <div className="form-note" key={field.id}>{field.label}: файловая загрузка не настроена.</div>
    }
    if (field.options.length) {
      const selected = field.options.find((option) => Object.is(option, value))
      return <label className="field" key={field.id}>{label}<select
        value={selected === undefined ? '' : JSON.stringify(selected)}
        required={field.required}
        onChange={(event) => {
          const option = field.options.find((item) => JSON.stringify(item) === event.target.value)
          if (option !== undefined) update(field.id, option)
          else onChange({ ...values, [field.id]: '' })
        }}
      ><option value="">Выберите значение</option>{field.options.map((option) => <option key={JSON.stringify(option)} value={JSON.stringify(option)}>{String(option)}</option>)}</select></label>
    }
    if (field.type === 'boolean') {
      return <label className="field dynamic-checkbox" key={field.id}><input
        type="checkbox"
        checked={value === true}
        onChange={(event) => update(field.id, event.target.checked)}
      />{label}</label>
    }
    const inputType = field.type === 'date' ? 'date' : field.type === 'number' || field.type === 'integer' ? 'number' : 'text'
    return <label className="field" key={field.id}>{label}<input
      type={inputType}
      required={field.required}
      minLength={field.type === 'string' ? field.minLength : undefined}
      maxLength={field.type === 'string' ? field.maxLength : undefined}
      min={field.type === 'number' || field.type === 'integer' ? field.minimum : undefined}
      max={field.type === 'number' || field.type === 'integer' ? field.maximum : undefined}
      step={field.type === 'integer' ? 1 : field.type === 'number' ? 'any' : undefined}
      value={value === undefined || typeof value === 'boolean' ? '' : String(value)}
      onChange={(event) => update(field.id, event.target.value)}
    /></label>
  })}</div>
}

function ConnectHint({ onClick }: { onClick: () => void }) {
  return <div className="connect-hint"><LockKeyhole size={18} /><div><strong>Подключите backend API</strong><span>Нужен действующий access token, выданный Keycloak.</span></div><button className="button button-secondary button-small" onClick={onClick}>Подключить</button></div>
}

function Overview({
  connected,
  definitions,
  tasks,
  onConnect,
  onNavigate,
  onStart,
  onComplete,
}: {
  connected: boolean
  definitions: ProcessDefinition[]
  tasks: ProcessTask[]
  onConnect: () => void
  onNavigate: (screen: Screen) => void
  onStart: (definition: ProcessDefinition) => void
  onComplete: (task: ProcessTask) => void
}) {
  return (
    <>
      <div className="welcome-banner">
        <div className="welcome-copy"><div className="eyebrow"><span className="eyebrow-dot" />PROCESS OPERATIONS</div><h2>Ваши процессы,<br /><span>в одном пространстве.</span></h2><p>Моделируйте процессы, запускайте экземпляры и управляйте задачами команды.</p><div className="welcome-actions"><button className="button button-white" onClick={() => onNavigate('modeler')}><Plus size={16} />Создать процесс</button><button className="banner-link" onClick={() => onNavigate('processes')}>Перейти к процессам <ArrowRight size={15} /></button></div></div>
        <div className="welcome-art" aria-hidden="true"><div className="art-glow" /><div className="art-node art-node-start" /><div className="art-line art-line-one" /><div className="art-node art-node-task"><Workflow size={20} /></div><div className="art-line art-line-two" /><div className="art-node art-node-check"><Check size={18} /></div><div className="art-orbit orbit-one" /><div className="art-orbit orbit-two" /><div className="art-caption">BPMN 2.0 · FLOW ENGINE</div></div>
      </div>

      {!connected && <ConnectHint onClick={onConnect} />}

      <div className="section-heading"><div><h2>Рабочая сводка</h2><p>Только данные из подключённого backend API</p></div><button className="link-button" onClick={() => onNavigate('processes')}>Все процессы <ArrowRight size={15} /></button></div>
      <div className="stats-grid">
        <StatCard label="Опубликованные процессы" value={connected ? String(definitions.length) : '—'} icon={<GitBranch size={19} />} tone="blue" trend="В вашем tenant" />
        <StatCard label="Мои задачи" value={connected ? String(tasks.length) : '—'} icon={<ListTodo size={19} />} tone="amber" trend="Текущая страница" />
        <StatCard label="В работе" value="—" icon={<Activity size={19} />} tone="green" trend="API не предоставляет сводный список" />
        <StatCard label="Среднее время" value="—" icon={<Clock3 size={19} />} tone="purple" trend="Откройте раздел «Аналитика»" />
      </div>

      <div className="dashboard-grid">
        <section className="panel dashboard-panel">
          <div className="panel-heading"><div><h2>Недавние процессы</h2><p>Доступные определения в вашем tenant</p></div><button className="icon-button" aria-label="Открыть список процессов" onClick={() => onNavigate('processes')}><MoreHorizontal size={19} /></button></div>
          {connected && definitions.length > 0 ? <div className="recent-list">{definitions.slice(0, 4).map((definition) => <div className="recent-item" key={definition.id}><div className="process-icon"><Workflow size={17} /></div><div className="recent-copy"><strong>{definition.name}</strong><span>{definition.key} · версия {definition.version}</span></div><button className="icon-button recent-play" aria-label={`Запустить ${definition.name}`} onClick={() => onStart(definition)}><Play size={15} /></button></div>)}</div> : <EmptyInline connected={connected} text="Опубликованные процессы появятся здесь." />}
          <button className="panel-footer-link" onClick={() => onNavigate('processes')}>Открыть каталог <ArrowRight size={15} /></button>
        </section>
        <section className="panel dashboard-panel">
          <div className="panel-heading"><div><h2>Мои задачи</h2><p>Назначенные вам задачи Flowable</p></div><span className="soft-count">{connected ? tasks.length : '—'}</span></div>
          {connected && tasks.length > 0 ? <div className="recent-list">{tasks.slice(0, 4).map((task) => <div className="recent-item task-recent" key={task.id}><div className="task-priority-dot" /><div className="recent-copy"><strong>{task.name}</strong><span>Экземпляр {task.processInstanceId.slice(0, 12)}…</span></div><button className="text-button task-open" onClick={() => onComplete(task)}>Открыть</button></div>)}</div> : <EmptyInline connected={connected} text="Назначенные вам задачи появятся здесь." />}
          <button className="panel-footer-link" onClick={() => onNavigate('tasks')}>Перейти во входящие <ArrowRight size={15} /></button>
        </section>
      </div>

      <div className="stage-note"><div className="stage-note-icon"><FileCode2 size={18} /></div><div><strong>Работа с процессами</strong><span>Поля форм приходят из BPMN metadata. Фактические длительности доступны в разделе аналитики, а SLA требует согласованных нормативов.</span></div><button className="text-button" onClick={() => onNavigate('analytics')}>Открыть аналитику <ArrowRight size={15} /></button></div>
    </>
  )
}

function StatCard({ label, value, icon, tone, trend }: { label: string; value: string; icon: ReactNode; tone: string; trend: string }) {
  return <div className="stat-card"><div className="stat-top"><span>{label}</span><div className={`stat-icon stat-${tone}`}>{icon}</div></div><div className="stat-value">{value}</div><div className="stat-trend">{trend}</div></div>
}

function EmptyInline({ connected, text }: { connected: boolean; text: string }) {
  return <div className="empty-inline"><div className="empty-inline-icon">{connected ? <Workflow size={19} /> : <LockKeyhole size={18} />}</div><span>{connected ? text : 'Подключите API, чтобы загрузить данные.'}</span></div>
}

function Analytics({ token, onConnect }: { token: string; onConnect: () => void }) {
  const [days, setDays] = useState(30)
  const [report, setReport] = useState<ProcessAnalytics | null>(null)
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState('')

  useEffect(() => {
    if (!token) {
      setReport(null)
      return
    }
    let active = true
    setLoading(true)
    setError('')
    void api.getAnalytics(token, days)
      .then((result) => { if (active) setReport(result) })
      .catch((reason: unknown) => { if (active) setError(reason instanceof Error ? reason.message : 'Не удалось загрузить аналитику.') })
      .finally(() => { if (active) setLoading(false) })
    return () => { active = false }
  }, [token, days])

  if (!token) return <ConnectHint onClick={onConnect} />
  if (loading) return <section className="panel analytics-empty"><RefreshCw className="spin" size={20} /><span>Загрузка исторических данных…</span></section>
  if (error) return <section className="panel analytics-empty"><CircleHelp size={20} /><span>{error}</span></section>

  const tasks = report?.tasks ?? []
  const totalCompleted = tasks.reduce((sum, task) => sum + task.completedCount, 0)
  const average = totalCompleted === 0
    ? 0
    : tasks.reduce((sum, task) => sum + task.averageDurationSeconds * task.completedCount, 0) / totalCompleted
  const longest = tasks[0]
  const maxAverage = Math.max(...tasks.map((task) => task.averageDurationSeconds), 1)

  return (
    <div className="analytics-layout">
      <section className="panel analytics-toolbar">
        <div><strong>Период анализа</strong><span>Завершённые userTask в вашем tenant</span></div>
        <label className="select-field"><span className="sr-only">Дней</span><select value={days} onChange={(event) => setDays(Number(event.target.value))}><option value={7}>7 дней</option><option value={30}>30 дней</option><option value={90}>90 дней</option><option value={365}>Год</option></select></label>
      </section>
      <div className="stats-grid analytics-stats">
        <StatCard label="Завершено задач" value={String(totalCompleted)} icon={<CheckCircle2 size={19} />} tone="green" trend={`За последние ${days} дней`} />
        <StatCard label="Среднее время шага" value={formatDuration(average)} icon={<Clock3 size={19} />} tone="purple" trend="Взвешенное по завершениям" />
        <StatCard label="Шагов в отчёте" value={String(tasks.length)} icon={<Workflow size={19} />} tone="blue" trend="Уникальные userTask" />
        <StatCard label="Самый долгий шаг" value={longest ? formatDuration(longest.averageDurationSeconds) : '—'} icon={<Activity size={19} />} tone="amber" trend={longest?.taskName ?? 'Нет исторических данных'} />
      </div>
      <section className="panel analytics-panel">
        <div className="panel-heading"><div><h2>Потенциальные узкие места</h2><p>Рейтинг по средней длительности завершения шага</p></div><span className="soft-count">{tasks.length}</span></div>
        {tasks.length === 0 ? <EmptyInline connected text="За выбранный период завершённых задач нет." /> : <div className="analytics-bars">{tasks.map((task) => <div className="analytics-row" key={`${task.processDefinitionKey}-${task.taskDefinitionKey}`}><div className="analytics-row-head"><strong>{task.taskName}</strong><span>{formatDuration(task.averageDurationSeconds)} · медиана {formatDuration(task.medianDurationSeconds)}</span></div><div className="analytics-bar-track"><div className="analytics-bar" style={{ width: `${Math.max(4, task.averageDurationSeconds / maxAverage * 100)}%` }} /></div><small>{task.processDefinitionKey} · {task.completedCount} завершено</small></div>)}</div>}
      </section>
      <div className="stage-note"><div className="stage-note-icon"><ShieldCheck size={18} /></div><div><strong>О SLA</strong><span>Сроки SLA не выдумываются: для расчёта нужен согласованный норматив по каждому процессу. Этот экран показывает фактические исторические длительности.</span></div></div>
    </div>
  )
}

function formatDuration(seconds: number) {
  if (!seconds) return '0 с'
  if (seconds < 60) return `${seconds.toFixed(1)} с`
  const minutes = seconds / 60
  if (minutes < 60) return `${minutes.toFixed(1)} мин`
  return `${(minutes / 60).toFixed(1)} ч`
}

function Processes({
  connected,
  definitions,
  query,
  onQueryChange,
  onStart,
  onModel,
  onConnect,
}: {
  connected: boolean
  definitions: ProcessDefinition[]
  query: string
  onQueryChange: (value: string) => void
  onStart: (definition: ProcessDefinition) => void
  onModel: () => void
  onConnect: () => void
}) {
  return (
    <section className="panel table-panel">
      <div className="panel-heading list-heading"><div><h2>Каталог процессов</h2><p>{connected ? `${definitions.length} определений в текущем tenant` : 'Подключите API, чтобы получить список'}</p></div><button className="button button-secondary button-small" onClick={onModel}><Plus size={15} />Моделировать</button></div>
      <div className="table-toolbar"><label className="search-field"><Search size={16} /><input value={query} onChange={(event) => onQueryChange(event.target.value)} placeholder="Поиск по названию или ключу" /></label><button className="filter-button"><Settings2 size={15} />Фильтры</button></div>
      {!connected ? <ConnectHint onClick={onConnect} /> : definitions.length === 0 ? <div className="empty-state"><div className="empty-icon"><GitBranch size={22} /></div><h3>{query ? 'Ничего не найдено' : 'Пока нет опубликованных процессов'}</h3><p>{query ? 'Измените поисковый запрос.' : 'Создайте BPMN-схему и опубликуйте её в текущем tenant.'}</p><button className="button button-primary" onClick={onModel}><Plus size={16} />Создать процесс</button></div> : (
        <div className="table-scroll"><table><thead><tr><th>Название</th><th>Ключ</th><th>Версия</th><th>Tenant</th><th /></tr></thead><tbody>
          {definitions.map((definition) => <tr key={definition.id}><td><div className="table-process"><div className="process-icon"><Workflow size={16} /></div><strong>{definition.name}</strong></div></td><td><span className="mono-badge">{definition.key}</span></td><td><span className="version-pill">v{definition.version}</span></td><td><span className="tenant-value">{definition.tenantId}</span></td><td><button className="button button-primary button-small" onClick={() => onStart(definition)}><Play size={14} />Запустить</button></td></tr>)}
        </tbody></table></div>
      )}
      <div className="table-foot"><span>Публикация новой версии выполняется из редактора BPMN.</span><button className="text-button" onClick={onModel}>Открыть редактор <ArrowRight size={14} /></button></div>
    </section>
  )
}

function Tasks({
  connected,
  page,
  pageIndex,
  busy,
  onComplete,
  onPageChange,
  onConnect,
}: {
  connected: boolean
  page: TaskPage | null
  pageIndex: number
  busy: boolean
  onComplete: (task: ProcessTask) => void
  onPageChange: (page: number) => void
  onConnect: () => void
}) {
  const [query, setQuery] = useState('')
  const filteredTasks = page?.items.filter((task) => {
    const text = `${task.name} ${task.processInstanceId}`.toLocaleLowerCase('ru')
    return text.includes(query.trim().toLocaleLowerCase('ru'))
  }) ?? []

  return (
    <section className="panel table-panel">
      <div className="panel-heading list-heading"><div><h2>Входящие задачи</h2><p>{connected ? 'Назначенные вашему пользователю задачи' : 'Список задач доступен после подключения API'}</p></div><span className="soft-count">{connected ? page?.items.length ?? 0 : '—'}</span></div>
      <div className="task-toolbar"><label className="search-field task-search"><Search size={15} /><input aria-label="Поиск задач" value={query} onChange={(event) => setQuery(event.target.value)} placeholder="Поиск по названию или ID" /></label><span className="toolbar-note"><ShieldCheck size={15} />Поиск по загруженной странице · доступ проверяет backend</span></div>
      {!connected ? <ConnectHint onClick={onConnect} /> : !page?.items.length ? <div className="empty-state"><div className="empty-icon empty-icon-green"><CheckCircle2 size={23} /></div><h3>Нет открытых задач</h3><p>Задачи появятся здесь после запуска процессов и назначения на текущего пользователя.</p></div> : !filteredTasks.length ? <div className="empty-inline"><span>На этой странице нет задач по заданному поиску.</span></div> : (
        <div className="task-list">{filteredTasks.map((task) => <div className="task-row" key={task.id}><div className="task-avatar">{task.name.slice(0, 1).toLocaleUpperCase('ru')}</div><div className="task-main"><strong>{task.name}</strong><span>Экземпляр <code>{task.processInstanceId}</code></span></div><div className="task-date"><span>Создана</span><strong>{formatDate(task.createdAt)}</strong></div><span className="status-pill status-active"><i />В работе</span><button className="button button-secondary button-small" onClick={() => onComplete(task)}>Открыть задачу <ArrowRight size={14} /></button></div>)}</div>
      )}
      {connected && page && <div className="pagination"><span>Страница {pageIndex + 1}</span><div><button className="button button-secondary button-small" disabled={pageIndex === 0 || busy} onClick={() => onPageChange(pageIndex - 1)}><ArrowLeft size={14} />Назад</button><button className="button button-secondary button-small" disabled={!page.hasNext || busy} onClick={() => onPageChange(pageIndex + 1)}>Далее<ArrowRight size={14} /></button></div></div>}
    </section>
  )
}

function InstanceCard({ instance }: { instance: ProcessInstance }) {
  return <div className="instance-result"><div className="instance-result-heading"><div className="instance-result-icon"><Activity size={18} /></div><div><span>Экземпляр процесса</span><h3>{instance.processDefinitionKey}</h3></div><span className={`status-pill ${instance.status === 'RUNNING' ? 'status-active' : 'status-complete'}`}><i />{instance.status === 'RUNNING' ? 'В работе' : 'Завершён'}</span></div><div className="instance-details"><div><span>Идентификатор</span><code>{instance.id}</code></div><div><span>Бизнес-ключ</span><strong>{instance.businessKey || 'Не задан'}</strong></div><div><span>Tenant</span><strong>{instance.tenantId}</strong></div></div></div>
}

export default App
