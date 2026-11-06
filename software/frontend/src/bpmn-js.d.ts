declare module 'bpmn-js/lib/Modeler' {
  interface ImportResult {
    warnings: Array<{ message?: string }>
  }

  class Modeler {
    constructor(options: { container: HTMLElement })
    importXML(xml: string): Promise<ImportResult>
    saveXML(options: { format: boolean }): Promise<{ xml?: string }>
    destroy(): void
    get(service: 'canvas'): {
      zoom(value: 'fit-viewport'): void
    }
  }

  export default Modeler
}
