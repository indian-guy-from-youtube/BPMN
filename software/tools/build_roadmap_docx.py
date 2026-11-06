import os
from pathlib import Path
import docx
from docx.shared import Pt, RGBColor, Mm
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import nsdecls, qn

def set_cell_margins(cell, top=100, bottom=100, left=150, right=150):
    tcPr = cell._tc.get_or_add_tcPr()
    tcMar = OxmlElement('w:tcMar')
    for m, val in [('top', top), ('bottom', bottom), ('left', left), ('right', right)]:
        node = OxmlElement(f'w:{m}')
        node.set(qn('w:w'), str(val))
        node.set(qn('w:type'), 'dxa')
        tcMar.append(node)
    tcPr.append(tcMar)

def create_roadmap_docx():
    doc = docx.Document()

    # Page setup (GOST 7.32 / KazNU)
    for section in doc.sections:
        section.top_margin = Mm(20)
        section.bottom_margin = Mm(20)
        section.left_margin = Mm(30)
        section.right_margin = Mm(15)
        section.page_width = Mm(210)
        section.page_height = Mm(297)

    # Base styling
    normal_style = doc.styles['Normal']
    normal_font = normal_style.font
    normal_font.name = 'Times New Roman'
    normal_font.size = Pt(12)
    normal_font.color.rgb = RGBColor(0, 0, 0)

    # Header
    p_hdr = doc.add_paragraph()
    p_hdr.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_hdr.paragraph_format.line_spacing = 1.15
    p_hdr.paragraph_format.space_after = Pt(4)
    run_inst = p_hdr.add_run("КАЗАХСКИЙ НАЦИОНАЛЬНЫЙ УНИВЕРСИТЕТ ИМЕНИ АЛЬ-ФАРАБИ\nФакультет информационных технологий • Кафедра «Информационные системы»\n")
    run_inst.font.name = 'Times New Roman'
    run_inst.font.size = Pt(11)
    run_inst.font.bold = True

    p_title = doc.add_paragraph()
    p_title.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_title.paragraph_format.line_spacing = 1.2
    p_title.paragraph_format.space_before = Pt(8)
    p_title.paragraph_format.space_after = Pt(14)
    run_t = p_title.add_run("ПОЭТАПНЫЙ ПЛАН И БЛОК-СХЕМА РАЗРАБОТКИ ДИПЛОМНОГО ПРОЕКТА\n")
    run_t.font.name = 'Times New Roman'
    run_t.font.size = Pt(14)
    run_t.font.bold = True

    run_sub = p_title.add_run("«Разработка информационной системы моделирования и исполнения бизнес-процессов (low-code платформы) с генерацией BPMN-схем по текстовому описанию на основе больших языковых моделей»")
    run_sub.font.name = 'Times New Roman'
    run_sub.font.size = Pt(12)
    run_sub.font.italic = True

    # Introductory text
    p_intro = doc.add_paragraph()
    p_intro.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    p_intro.paragraph_format.first_line_indent = Mm(12.5)
    p_intro.paragraph_format.line_spacing = 1.5
    p_intro.paragraph_format.space_after = Pt(10)
    p_intro.add_run(
        "Настоящий план регламентирует сквозной жизненный цикл выполнения выпускной квалификационной работы, "
        "детализируя каждый этап по принципу: ЧТО выполняется (содержание задач), ГДЕ выполняется (архитектурные компоненты, "
        "стек технологий и репозитории) и КАК выполняется (пошаговая инженерная методика и инструменты). "
        "Общая продолжительность реализации составляет 20 недель."
    )

    stages = [
        {
            "num": "Этап 1",
            "name": "Предпроектный анализ, моделирование AS-IS и ТЗ",
            "time": "Недели 1–2",
            "what": "Анализ предметной области и регламентов согласования у заказчика (отпуск, командировка, закупки). Сбор метрик задержек ручной обработки. Формирование ТЗ по ГОСТ 34.602-2020.",
            "where": "Аналитическая среда: MS Word, Draw.io / bpmn.io. Папка: docs/requirements/.",
            "how": "1. Фиксация регламентов и должностных ролей участников.\n2. Построение диаграмм процессов AS-IS в BPMN 2.0.\n3. Замер исходного хронометража (AS-IS время согласования).\n4. Фиксация функциональных рамок MVP (версия 1.0 без сложных подпроцессов).",
            "output": "Техническое задание, схемы AS-IS, матрица требований и хронометража."
        },
        {
            "num": "Этап 2",
            "name": "Проектирование системной архитектуры и спецификации DSL",
            "time": "Недели 3–4",
            "what": "Проектирование диаграмм C4 (Context, Container, Component), схемы БД (ER), спецификации промежуточного языка JSON DSL и схемы динамических форм.",
            "where": "PlantUML, schemas/process-dsl.schema.json, docs/architecture/, OpenAPI (swagger.yaml).",
            "how": "1. Разработка JSON Schema для DSL (steps, roles, gateways, transitions, fields).\n2. Проектирование модели мультиарендности (колонка tenant_id и контекст).\n3. Проектирование структуры реляционных таблиц PostgreSQL 16.\n4. Описание контрактов REST API (OpenAPI 3.0).",
            "output": "C4-модель, ER-диаграмма, схема schemas/process-dsl.json, спецификация API."
        },
        {
            "num": "Этап 3",
            "name": "Разработка ядра бэкенда и движка исполнения (Core Backend)",
            "time": "Недели 5–7",
            "what": "Инициализация проекта Spring Boot 3, интеграция процессного движка Flowable 7, реализация Multi-tenancy и защиты через Keycloak.",
            "where": "Репозиторий backend/ (Java 21, Spring Boot 3, PostgreSQL, Keycloak, Docker Compose).",
            "how": "1. Настройка стартера flowable-spring-boot-starter-process с tenantId.\n2. Реализация TenantContextHolder (перехват заголовка X-Tenant-ID / JWT claim).\n3. Интеграция Spring Security с Resource Server (Keycloak OIDC).\n4. Разработка сервисов ProcessInstanceService, TaskService, HistoryService.\n5. Интеграционные тесты с Testcontainers.",
            "output": "Исполняемое ядро бэкенда с REST API, интеграция с Flowable 7 и PostgreSQL."
        },
        {
            "num": "Этап 4",
            "name": "Разработка клиентского веб-интерфейса и PWA",
            "time": "Недели 8–10",
            "what": "Создание веб-приложения: встроенный редактор схем на базе bpmn-js, конструктор/рендерер динамических форм и кабинет задач сотрудника.",
            "where": "Репозиторий frontend/ (TypeScript, React 18, Vite, Tailwind CSS, bpmn-js).",
            "how": "1. Встраивание bpmn-js с ограничением палитры (Start/End, UserTask, ServiceTask, Gateways, Timer).\n2. Разработка рендерера веб-форм по JSON Schema.\n3. Создание кабинета пользователя (Inbox): фильтры задач, SLA-таймеры, действия («Согласовать», «Отклонить»).\n4. Конфигурация Service Worker для поддержки режима PWA.",
            "output": "SPA/PWA веб-интерфейс с графическим редактором и кабинетом задач."
        },
        {
            "num": "Этап 5",
            "name": "Разработка модуля ИИ-генерации схем и валидации",
            "time": "Недели 11–13",
            "what": "Создание интеллектуального сервиса синтеза процессов из текста на русском языке с контуром автоматического самоисправления (Self-Correction Loop).",
            "where": "Модуль backend/ai/ или ai-service/ (Spring AI / LangChain4j, Ollama / API LLM).",
            "how": "1. Разработка системных промптов с грамматикой JSON DSL и few-shot примерами.\n2. Построение контура валидации: синтаксис JSON -> JSON Schema -> семантика графа (достижимость финала, отсутствие тупиков).\n3. Реализация контура самокоррекции при ошибках валидации (до 3 повторных обращений к LLM с выводом стека ошибок).\n4. Модуль трансляции: JSON DSL -> BPMN 2.0 XML (с авто-расстановкой координат).\n5. Бенчмарк на тестовой выборке из 30–50 описаний процессов.",
            "output": "ИИ-модуль генерации с подтвержденной валидностью >= 90%, тестовый датасет."
        },
        {
            "num": "Этап 6",
            "name": "Реализация процессной аналитики и выявления узких мест",
            "time": "Недели 14–15",
            "what": "Разработка модуля аналитики выполнения регламентов: подсчет средней длительности шагов, соблюдение SLA, выявление узких мест (bottlenecks).",
            "where": "Бэкенд (Flowable HistoryService) + дашборд во фронтенде (Chart.js / Recharts).",
            "how": "1. Построение агрегационных SQL-запросов к таблицам истории ACT_HI_*.\n2. Алгоритм вычисления среднего и медианного времени на каждом шаге.\n3. Отображение карты задержек (цветовая тепловая схема на графе процесса).\n4. Экспорт аналитических отчетов в форматы CSV/Excel.",
            "output": "Интерактивный аналитический дашборд с картой задержек и экспортом данных."
        },
        {
            "num": "Этап 7",
            "name": "CI/CD, контейнеризация и нагрузочное тестирование",
            "time": "Недели 16–17",
            "what": "Контейнеризация сервисов, написание Helm-чартов для Kubernetes, автоматизация сборки в Jenkins, тестирование под нагрузкой.",
            "where": "Репозиторий infra/ (Dockerfiles, Helm charts, Jenkinsfile, k6 scripts).",
            "how": "1. Multi-stage Dockerfile для backend (JRE 21 Alpine) и frontend (Nginx).\n2. Helm-чарт с конфигурацией 2-х реплик бэкенда, probes (liveness/readiness), Ingress.\n3. Jenkins пайплайн: сборка -> тесты -> SonarQube Quality Gate -> Push образов -> Deploy.\n4. Нагрузочное тестирование k6 (100 одновременных пользователей, отклик API < 500 мс).",
            "output": "Helm-пакет, автоматизированный CI/CD пайплайн, отчет о нагрузочном тестировании."
        },
        {
            "num": "Этап 8",
            "name": "Опытная эксплуатация, замеры эффекта и защита ВКР",
            "time": "Недели 18–20",
            "what": "Пилотное внедрение 3–5 процессов у заказчика, фиксация сокращения времени согласования, оформление текста ВКР и презентации.",
            "where": "Организация заказчика, текст ВКР (MS Word по ГОСТ 7.32 / СТ РК), слайды защиты.",
            "how": "1. Развертывание платформы и запуск процессов «Отпуск», «Командировка», «Закупка ТМЦ».\n2. Замер времени TO-BE и подтверждение сокращения срока согласования >= 30%.\n3. Оформление пояснительной записки ВКР (включая аннотацию на 3 языках).\n4. Подписание Акта внедрения заказчиком.\n5. Подготовка презентации и демонстрационного сценария для комиссии ГАК.",
            "output": "Пояснительная записка ВКР, Акт внедрения, презентация и демо-стенд к защите."
        }
    ]

    for st in stages:
        p_st = doc.add_paragraph()
        p_st.paragraph_format.space_before = Pt(12)
        p_st.paragraph_format.space_after = Pt(4)
        p_st.paragraph_format.first_line_indent = Mm(0)

        r_num = p_st.add_run(f"📌 {st['num']}: {st['name']} ({st['time']})\n")
        r_num.font.name = 'Times New Roman'
        r_num.font.size = Pt(13)
        r_num.font.bold = True
        r_num.font.color.rgb = RGBColor(16, 75, 145)

        table = doc.add_table(rows=4, cols=2)
        table.alignment = WD_TABLE_ALIGNMENT.CENTER
        table.autofit = True

        col_widths = [Mm(35), Mm(130)]
        rows_data = [
            ("ЧТО ДЕЛАТЬ:", st["what"]),
            ("ГДЕ ДЕЛАТЬ:", st["where"]),
            ("КАК ДЕЛАТЬ:", st["how"]),
            ("АРТЕФАКТ:", st["output"])
        ]

        for idx, (lbl, val) in enumerate(rows_data):
            row_cells = table.rows[idx].cells
            set_cell_margins(row_cells[0], top=60, bottom=60, left=80, right=80)
            set_cell_margins(row_cells[1], top=60, bottom=60, left=80, right=80)

            p0 = row_cells[0].paragraphs[0]
            p0.alignment = WD_ALIGN_PARAGRAPH.RIGHT
            p0.paragraph_format.line_spacing = 1.15
            p0.paragraph_format.space_after = Pt(0)
            p0.paragraph_format.space_before = Pt(0)
            r0 = p0.add_run(lbl)
            r0.font.name = 'Times New Roman'
            r0.font.size = Pt(11)
            r0.font.bold = True

            p1 = row_cells[1].paragraphs[0]
            p1.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
            p1.paragraph_format.line_spacing = 1.15
            p1.paragraph_format.space_after = Pt(0)
            p1.paragraph_format.space_before = Pt(0)
            r1 = p1.add_run(val)
            r1.font.name = 'Times New Roman'
            r1.font.size = Pt(11)

            # cell styling
            tcPr0 = row_cells[0]._tc.get_or_add_tcPr()
            shd0 = parse_xml(f'<w:shd {nsdecls("w")} w:fill="F8FAFC"/>')
            tcPr0.append(shd0)

            tcPr1 = row_cells[1]._tc.get_or_add_tcPr()
            shd1 = parse_xml(f'<w:shd {nsdecls("w")} w:fill="FFFFFF"/>')
            tcPr1.append(shd1)

            for c in row_cells:
                tcPr = c._tc.get_or_add_tcPr()
                borders = parse_xml(
                    f'<w:tcBorders {nsdecls("w")}>'
                    f'<w:top w:val="single" w:sz="4" w:space="0" w:color="E2E8F0"/>'
                    f'<w:left w:val="single" w:sz="4" w:space="0" w:color="E2E8F0"/>'
                    f'<w:bottom w:val="single" w:sz="4" w:space="0" w:color="E2E8F0"/>'
                    f'<w:right w:val="single" w:sz="4" w:space="0" w:color="E2E8F0"/>'
                    f'</w:tcBorders>'
                )
                tcPr.append(borders)

    p_split_title = doc.add_paragraph()
    p_split_title.paragraph_format.space_before = Pt(16)
    p_split_title.paragraph_format.space_after = Pt(6)
    r_split_title = p_split_title.add_run("РАСПРЕДЕЛЕНИЕ РАБОТ МЕЖДУ ДВУМЯ УЧАСТНИКАМИ")
    r_split_title.font.name = 'Times New Roman'
    r_split_title.font.size = Pt(13)
    r_split_title.font.bold = True
    r_split_title.font.color.rgb = RGBColor(16, 75, 145)

    p_split_intro = doc.add_paragraph()
    p_split_intro.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    p_split_intro.paragraph_format.first_line_indent = Mm(12.5)
    p_split_intro.paragraph_format.line_spacing = 1.3
    p_split_intro.add_run(
        "Распределение основано на владении техническими направлениями. Этапы 1 и 2, "
        "интеграционные проверки и этап 8 выполняются совместно; на этапах 6 и 7 "
        "ответственность разделяется по компонентам."
    )

    split_assignments = [
        (
            "Участник 1 — серверная платформа и эксплуатация",
            "Этап 3: backend, Flowable, multi-tenancy, Keycloak, REST API и интеграционные тесты. "
            "Этап 6: backend-аналитика по истории процессов и SLA. Этап 7: контейнеризация backend, "
            "Helm/Kubernetes, CI/CD и нагрузочные тесты API."
        ),
        (
            "Участник 2 — моделирование и клиентские функции",
            "Этап 4: BPMN-редактор, динамические формы, Inbox и PWA. Этап 5: AI-генерация, "
            "валидация DSL, самоисправление и трансляция DSL в BPMN. Этап 6: дашборд, карта "
            "задержек и экспорт; этап 7: сборка и контейнеризация frontend."
        ),
        (
            "Совместная работа и точки интеграции",
            "Этап 1: требования, процессы AS-IS и метрики. Этап 2: архитектура, модель данных, "
            "DSL и API-контракты, которые фиксируются до параллельной разработки. Участники "
            "совместно интегрируют клиент и сервер, проверяют сквозной сценарий и выполняют "
            "этап 8: пилот, замер эффекта, пояснительная записка, презентация и демонстрация."
        ),
    ]
    split_table = doc.add_table(rows=len(split_assignments), cols=2)
    split_table.alignment = WD_TABLE_ALIGNMENT.CENTER
    split_table.autofit = True
    for idx, (owner, responsibilities) in enumerate(split_assignments):
        owner_cell, responsibilities_cell = split_table.rows[idx].cells
        set_cell_margins(owner_cell, top=80, bottom=80, left=100, right=100)
        set_cell_margins(responsibilities_cell, top=80, bottom=80, left=100, right=100)

        owner_paragraph = owner_cell.paragraphs[0]
        owner_paragraph.paragraph_format.space_after = Pt(0)
        owner_run = owner_paragraph.add_run(owner)
        owner_run.font.name = 'Times New Roman'
        owner_run.font.size = Pt(10)
        owner_run.font.bold = True

        responsibilities_paragraph = responsibilities_cell.paragraphs[0]
        responsibilities_paragraph.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        responsibilities_paragraph.paragraph_format.line_spacing = 1.15
        responsibilities_paragraph.paragraph_format.space_after = Pt(0)
        responsibilities_run = responsibilities_paragraph.add_run(responsibilities)
        responsibilities_run.font.name = 'Times New Roman'
        responsibilities_run.font.size = Pt(10)

        for cell in (owner_cell, responsibilities_cell):
            tc_pr = cell._tc.get_or_add_tcPr()
            fill = "F8FAFC" if cell is owner_cell else "FFFFFF"
            shading = parse_xml(
                f'<w:shd {nsdecls("w")} w:fill="{fill}"/>'
            )
            tc_pr.append(shading)
            tc_pr.append(parse_xml(
                f'<w:tcBorders {nsdecls("w")}>'
                f'<w:top w:val="single" w:sz="4" w:space="0" w:color="E2E8F0"/>'
                f'<w:left w:val="single" w:sz="4" w:space="0" w:color="E2E8F0"/>'
                f'<w:bottom w:val="single" w:sz="4" w:space="0" w:color="E2E8F0"/>'
                f'<w:right w:val="single" w:sz="4" w:space="0" w:color="E2E8F0"/>'
                f'</w:tcBorders>'
            ))

    output_dir = Path(__file__).resolve().parents[2] / "documents" / "reports"
    output_dir.mkdir(parents=True, exist_ok=True)
    out_file = output_dir / "План_и_Блок_схема_разработки_ВКР.docx"
    doc.save(str(out_file))
    print(f"Roadmap DOCX saved: {out_file} ({out_file.stat().st_size} bytes)")

if __name__ == "__main__":
    create_roadmap_docx()
