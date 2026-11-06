import { forwardRef, useEffect, useImperativeHandle, useRef } from 'react'
import 'bpmn-js/dist/assets/diagram-js.css'
import 'bpmn-js/dist/assets/bpmn-js.css'
import 'bpmn-js/dist/assets/bpmn-font/css/bpmn.css'
import { restrictedPaletteModule } from './RestrictedPaletteProvider'

interface ModelerInstance {
  importXML(xml: string): Promise<{ warnings: Array<{ message?: string }> }>
  saveXML(options: { format: boolean }): Promise<{ xml?: string }>
  destroy(): void
  get(service: 'canvas'): { zoom(value: 'fit-viewport'): void }
}

export interface BpmnEditorHandle {
  exportXml: () => Promise<string>
  importXml: (xml: string) => Promise<void>
  reset: () => Promise<void>
}

interface BpmnEditorProps {
  onMessage: (message: string) => void
}

const starterDiagram = `<?xml version="1.0" encoding="UTF-8"?>
<bpmn:definitions xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance"
  xmlns:bpmn="http://www.omg.org/spec/BPMN/20100524/MODEL"
  xmlns:bpmndi="http://www.omg.org/spec/BPMN/20100524/DI"
  xmlns:dc="http://www.omg.org/spec/DD/20100524/DC"
  xmlns:di="http://www.omg.org/spec/DD/20100524/DI"
  id="Definitions_Stage4" targetNamespace="http://bpmn.io/schema/bpmn">
  <bpmn:process id="approvalProcess" name="Пример процесса согласования" isExecutable="true">
    <bpmn:startEvent id="StartEvent_1" name="Заявка создана">
      <bpmn:outgoing>Flow_1</bpmn:outgoing>
    </bpmn:startEvent>
    <bpmn:userTask id="Task_Review" name="Рассмотреть заявку">
      <bpmn:incoming>Flow_1</bpmn:incoming>
      <bpmn:outgoing>Flow_2</bpmn:outgoing>
    </bpmn:userTask>
    <bpmn:endEvent id="EndEvent_1" name="Завершено">
      <bpmn:incoming>Flow_2</bpmn:incoming>
    </bpmn:endEvent>
    <bpmn:sequenceFlow id="Flow_1" sourceRef="StartEvent_1" targetRef="Task_Review" />
    <bpmn:sequenceFlow id="Flow_2" sourceRef="Task_Review" targetRef="EndEvent_1" />
  </bpmn:process>
  <bpmndi:BPMNDiagram id="BPMNDiagram_1">
    <bpmndi:BPMNPlane id="BPMNPlane_1" bpmnElement="approvalProcess">
      <bpmndi:BPMNShape id="StartEvent_1_di" bpmnElement="StartEvent_1">
        <dc:Bounds x="160" y="160" width="36" height="36" />
      </bpmndi:BPMNShape>
      <bpmndi:BPMNShape id="Task_Review_di" bpmnElement="Task_Review">
        <dc:Bounds x="280" y="138" width="120" height="80" />
      </bpmndi:BPMNShape>
      <bpmndi:BPMNShape id="EndEvent_1_di" bpmnElement="EndEvent_1">
        <dc:Bounds x="490" y="160" width="36" height="36" />
      </bpmndi:BPMNShape>
      <bpmndi:BPMNEdge id="Flow_1_di" bpmnElement="Flow_1">
        <di:waypoint x="196" y="178" />
        <di:waypoint x="280" y="178" />
      </bpmndi:BPMNEdge>
      <bpmndi:BPMNEdge id="Flow_2_di" bpmnElement="Flow_2">
        <di:waypoint x="400" y="178" />
        <di:waypoint x="490" y="178" />
      </bpmndi:BPMNEdge>
    </bpmndi:BPMNPlane>
  </bpmndi:BPMNDiagram>
</bpmn:definitions>`

const BpmnEditor = forwardRef<BpmnEditorHandle, BpmnEditorProps>(function BpmnEditor(
  { onMessage },
  ref,
) {
  const hostRef = useRef<HTMLDivElement>(null)
  const modelerRef = useRef<ModelerInstance | null>(null)

  useImperativeHandle(ref, () => ({
    async exportXml() {
      if (!modelerRef.current) throw new Error('Редактор BPMN ещё не готов.')
      const { xml } = await modelerRef.current.saveXML({ format: true })
      if (!xml) throw new Error('Редактор не вернул BPMN XML.')
      return xml
    },
    async importXml(xml) {
      if (!modelerRef.current) throw new Error('Редактор BPMN ещё не готов.')
      const { warnings } = await modelerRef.current.importXML(xml)
      modelerRef.current.get('canvas').zoom('fit-viewport')
      onMessage(
        warnings.length
          ? `Диаграмма загружена с предупреждениями: ${warnings.length}. Проверьте её перед публикацией.`
          : 'Диаграмма загружена.',
      )
    },
    async reset() {
      if (!modelerRef.current) throw new Error('Редактор BPMN ещё не готов.')
      await modelerRef.current.importXML(starterDiagram)
      modelerRef.current.get('canvas').zoom('fit-viewport')
    },
  }))

  useEffect(() => {
    let disposed = false
    let modeler: ModelerInstance | null = null
    void import('bpmn-js/lib/Modeler')
      .then(({ default: Modeler }) => {
        if (disposed || !hostRef.current) return
        const options = {
          container: hostRef.current,
          additionalModules: [restrictedPaletteModule],
        }
        modeler = new Modeler(options)
        modelerRef.current = modeler
        return modeler.importXML(starterDiagram).then(({ warnings }) => {
          if (disposed || !modeler) return
          modeler.get('canvas').zoom('fit-viewport')
          if (warnings.length) onMessage(`В примере BPMN обнаружены предупреждения: ${warnings.length}.`)
        })
      })
      .catch(() => {
        if (!disposed) onMessage('Не удалось загрузить стартовую BPMN-диаграмму.')
      })

    return () => {
      disposed = true
      modeler?.destroy()
      modelerRef.current = null
    }
  }, [onMessage])

  return <div className="bpmn-canvas" ref={hostRef} aria-label="Редактор BPMN" />
})

export default BpmnEditor
