interface PaletteAction {
  click: (event: Event) => void
  dragstart: (event: Event) => void
}

interface PaletteEntry {
  group: string
  className: string
  title: string
  action: PaletteAction
}

interface PaletteEntries {
  [id: string]: PaletteEntry | { group: string; separator: true } | undefined
}

interface PaletteService {
  registerProvider(priority: number, provider: RestrictedPaletteProvider): void
}

interface CreateService {
  start(event: Event, shape: unknown): void
}

interface ElementFactory {
  createShape(attributes: { type: string; eventDefinitionType?: string }): unknown
}

type Translate = (text: string) => string

class RestrictedPaletteProvider {
  static $inject = ['palette', 'create', 'elementFactory', 'translate']

  private readonly create: CreateService
  private readonly elementFactory: ElementFactory
  private readonly translate: Translate

  constructor(
    palette: PaletteService,
    create: CreateService,
    elementFactory: ElementFactory,
    translate: Translate,
  ) {
    this.create = create
    this.elementFactory = elementFactory
    this.translate = translate
    palette.registerProvider(500, this)
  }

  getPaletteEntries() {
    return (entries: PaletteEntries) => {
      delete entries['create.intermediate-event']
      delete entries['create.data-object']
      delete entries['create.data-store']
      delete entries['create.subprocess-expanded']
      delete entries['create.participant-expanded']
      delete entries['create.group']
      entries['create.task'] = this.createEntry('bpmn:UserTask', 'Create user task', 'bpmn-icon-user-task')
      entries['create.service-task'] = this.createEntry(
        'bpmn:ServiceTask',
        'Create service task',
        'bpmn-icon-service',
      )
      entries['create.timer-event'] = this.createEntry(
        'bpmn:IntermediateCatchEvent',
        'Create timer event',
        'bpmn-icon-intermediate-event-catch-timer',
        'event',
        'bpmn:TimerEventDefinition',
      )
      return entries
    }
  }

  private createEntry(
    type: string,
    label: string,
    className: string,
    group = 'activity',
    eventDefinitionType?: string,
  ): PaletteEntry {
    const shape = this.elementFactory.createShape({ type, eventDefinitionType })
    const start = (event: Event) => this.create.start(event, shape)
    return {
      group,
      className,
      title: this.translate(label),
      action: { click: start, dragstart: start },
    }
  }
}

export const restrictedPaletteModule = {
  __init__: ['restrictedPaletteProvider'],
  restrictedPaletteProvider: ['type', RestrictedPaletteProvider],
}
