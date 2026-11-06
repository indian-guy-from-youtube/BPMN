from pathlib import Path
import sys

from docx import Document
from docx.enum.section import WD_SECTION
from docx.enum.table import WD_CELL_VERTICAL_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.shared import Cm, Inches, Pt
from docx.oxml import OxmlElement
from docx.oxml.ns import qn


ROOT = Path(__file__).resolve().parents[2]
REPORTS = ROOT / "documents" / "reports"
ASSETS = REPORTS / "screenshots"
REPORT_PATH = REPORTS / "Общий_отчет_о_работе_над_проектом.docx"


def write_screenshot_pages():
    ASSETS.mkdir(parents=True, exist_ok=True)
    structure = """<!doctype html>
<html lang="ru"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Структура проекта</title>
<style>
*{box-sizing:border-box;font-weight:400}body{margin:0;background:#fff;font:15px Arial,sans-serif;color:#172033}
.screen{width:min(460px,100%);min-height:700px;margin:0 auto;padding:30px;background:#fff}
h1{font-size:25px;margin:0 0 8px;color:#10294b}p.sub{color:#607089;margin:0 0 22px}
.row{display:flex;gap:16px}.card{width:50%;border:1px solid #d6deea;border-radius:10px;padding:16px;background:#fafcff}
.card h2{font-size:19px;margin:0 0 14px}.item{margin:9px 0;padding:10px;border-radius:8px;background:#edf3fa}
.item strong{display:block;color:#193e67;margin-bottom:3px}.foot{margin-top:20px;padding-top:12px;border-top:1px solid #d6deea;color:#61718a;font-size:12px}
@media(max-width:620px){.row{flex-direction:column}.card{width:100%}}
</style>
<body><main class="screen" id="project-structure"><h1>Общая структура проекта</h1>
<p class="sub">Две общие папки: программная часть и документы</p><div class="row">
<section class="card"><h2>software/</h2>
<div class="item"><strong>backend/</strong>Spring Boot, Flowable, REST API, AI draft endpoint, тесты</div>
<div class="item"><strong>frontend/</strong>React, TypeScript, BPMN-редактор и интерфейс задач</div>
<div class="item"><strong>tools/</strong>скрипты генерации документов</div></section>
<section class="card"><h2>documents/</h2>
<div class="item"><strong>project/docs/</strong>требования, архитектура, статус</div>
<div class="item"><strong>participants/</strong>планы программистов 1 и 2</div>
<div class="item"><strong>contracts/</strong>OpenAPI и JSON Schema</div>
<div class="item"><strong>diagrams/</strong>Draw.io и Mermaid</div>
<div class="item"><strong>reports/</strong>отчёты DOCX и иллюстрации</div></section></div>
<div class="foot">Снимок создан для отчёта по фактической структуре каталогов проекта.</div></main></body></html>"""

    architecture = """<!doctype html>
<html lang="ru"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Архитектура проекта</title>
<style>
*{box-sizing:border-box;font-weight:400}body{margin:0;background:#fff;font:14px Arial,sans-serif;color:#172033}
.screen{width:min(460px,100%);min-height:700px;margin:0 auto;padding:28px;background:#fff}
h1{font-size:24px;margin:0 0 8px;color:#10294b}.sub{color:#607089;margin:0 0 34px}
.flow{display:flex;align-items:center;justify-content:center;gap:7px;margin:26px 0 38px}
.box{width:148px;min-height:115px;padding:13px 9px;text-align:center;border-radius:10px;border:2px solid #7fa2ca;background:#f1f7ff;display:flex;flex-direction:column;justify-content:center;gap:8px}
.box b{font-size:16px;color:#173b63}.box span{font-size:12px;color:#53677f}.arrow{font-size:23px;color:#56789d}
.security{margin:0 auto;width:680px;border:1px solid #bdcadd;background:#fafcff;border-radius:10px;padding:16px;text-align:center;line-height:1.55}
.note{margin-top:24px;padding:14px;border-left:5px solid #d4a84b;background:#fff9e9;color:#5f4b24}
@media(max-width:700px){.flow{flex-wrap:nowrap;gap:4px}.box{width:calc(25% - 3px);min-height:90px;padding:8px 4px}.box b{font-size:13px}.box span{font-size:10px}.arrow{display:none}.security{width:100%;padding:10px;font-size:12px;line-height:1.35}.note{margin-top:12px;padding:10px;font-size:12px}}
</style>
<body><main class="screen" id="architecture"><h1>Архитектура вертикального среза</h1>
<p class="sub">Основные программные компоненты и внешняя AI-интеграция</p>
<div class="flow">
<div class="box"><b>React + bpmn-js</b><span>моделирование и задачи</span></div><div class="arrow">→</div>
<div class="box"><b>Spring Boot</b><span>REST API, JWT, tenant</span></div><div class="arrow">→</div>
<div class="box"><b>Flowable 7</b><span>процессы и задачи</span></div><div class="arrow">→</div>
<div class="box"><b>PostgreSQL</b><span>хранение движка</span></div>
</div>
<div class="security"><b>AI draft route</b><br>Spring Boot → OpenAI-compatible provider (по умолчанию локальный Ollama).<br>Ответ проходит JSON Schema и семантическую проверку до преобразования в BPMN.</div>
<div class="note">Публикация черновика выполняется вручную. JWT Resource Server проверяет issuer и подпись; tenant берётся из проверенного claim. Реальный AI provider и Keycloak realm требуют настройки.</div>
</main></body></html>"""

    ai_ui = """<!doctype html>
<html lang="ru"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>AI-черновик BPMN</title>
<style>
*{box-sizing:border-box;font-weight:400}body{margin:0;background:#f4f7fb;font:14px Arial,sans-serif;color:#172033}
.screen{width:min(480px,100%);margin:0 auto;padding:24px}
.top{font-size:12px;color:#62738c;margin-bottom:16px}.card{background:#fff;border:1px solid #d6deea;border-radius:12px;padding:20px}
.badge{display:inline-block;padding:5px 10px;border-radius:14px;background:#edf2ff;color:#4259bd;font-size:12px}
h1{font-size:22px;margin:12px 0 7px;color:#193e67}p{line-height:1.5;color:#607089;margin:7px 0 16px}
.label{font-size:13px;color:#33465e;margin-bottom:7px}.field{border:1px solid #cad5e4;border-radius:7px;padding:12px;line-height:1.5;color:#33465e;background:#fff}
.hint{font-size:11px;color:#71819a;line-height:1.5;margin:8px 0 16px}
.lock{padding:10px;border-radius:7px;background:#fff8e9;color:#6b572e;font-size:12px;line-height:1.5}
.button{margin-top:14px;padding:12px;border-radius:7px;background:#a5b2f3;color:#fff;text-align:center}
.divider{border:0;border-top:1px solid #e2e8f0;margin:20px 0}
.steps{display:flex;flex-direction:column;gap:8px}.step{padding:10px;border:1px solid #d6deea;border-radius:7px;background:#fafcff}
.step span{color:#65758b}.note{font-size:11px;color:#6a7890;margin-top:16px;line-height:1.5}
</style>
<body><main class="screen"><div class="top">Flowspace / Моделирование</div>
<section class="card"><span class="badge">AI · ЧЕРНОВИК</span>
<h1>Создать процесс по описанию</h1>
<p>Сформируйте проверяемую основу BPMN-схемы. Результат не публикуется автоматически.</p>
<div class="label">Описание процесса</div>
<div class="field">Получить заявку, проверить комплектность документов, запросить недостающие данные при необходимости и завершить рассмотрение.</div>
<div class="hint">Используйте синтетическое или разрешённое обезличенное описание. Текст передаётся настроенному AI-провайдеру.</div>
<div class="lock">Для запроса необходим access token с правом process:write.</div>
<div class="button">Сгенерировать черновик</div>
<hr class="divider">
<div class="label">После генерации</div>
<div class="steps"><div class="step">1. <span>DSL проходит schema и semantic validation</span></div>
<div class="step">2. <span>Проверенный DSL преобразуется в BPMN 2.0</span></div>
<div class="step">3. <span>Аналитик проверяет схему и только затем публикует</span></div></div>
<div class="note">Иллюстрация пользовательского сценария. Реальный вызов модели требует настроенного provider и авторизации.</div>
</section></main></body></html>"""
    (ASSETS / "project-structure.html").write_text(structure, encoding="utf-8")
    (ASSETS / "backend-architecture.html").write_text(architecture, encoding="utf-8")
    (ASSETS / "stage5-ai-ui.html").write_text(ai_ui, encoding="utf-8")


def set_cell_shading(cell, fill):
    properties = cell._tc.get_or_add_tcPr()
    shading = OxmlElement("w:shd")
    shading.set(qn("w:fill"), fill)
    properties.append(shading)


def add_page_number(paragraph):
    paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = paragraph.add_run()
    run.font.name = "Times New Roman"
    run.font.size = Pt(12)
    begin = OxmlElement("w:fldChar")
    begin.set(qn("w:fldCharType"), "begin")
    instruction = OxmlElement("w:instrText")
    instruction.set(qn("xml:space"), "preserve")
    instruction.text = " PAGE "
    separate = OxmlElement("w:fldChar")
    separate.set(qn("w:fldCharType"), "separate")
    value = OxmlElement("w:t")
    value.text = "2"
    end = OxmlElement("w:fldChar")
    end.set(qn("w:fldCharType"), "end")
    run._r.extend([begin, instruction, separate, value, end])


def configure_document(document):
    section = document.sections[0]
    section.page_width = Cm(21)
    section.page_height = Cm(29.7)
    section.left_margin = Cm(3)
    section.right_margin = Cm(1.5)
    section.top_margin = Cm(2)
    section.bottom_margin = Cm(2)
    section.different_first_page_header_footer = True
    add_page_number(section.footer.paragraphs[0])

    normal = document.styles["Normal"]
    normal.font.name = "Times New Roman"
    normal.font.size = Pt(14)
    normal.font.bold = False
    normal._element.rPr.rFonts.set(qn("w:eastAsia"), "Times New Roman")
    normal.paragraph_format.line_spacing = 1.5
    normal.paragraph_format.first_line_indent = Cm(1.25)
    normal.paragraph_format.space_before = Pt(0)
    normal.paragraph_format.space_after = Pt(0)
    for style_name in ("Title", "Subtitle", "Heading 1", "Heading 2", "Heading 3"):
        style = document.styles[style_name]
        style.font.name = "Times New Roman"
        style.font.size = Pt(14)
        style.font.bold = False
        style._element.rPr.rFonts.set(qn("w:eastAsia"), "Times New Roman")


def add_text(document, text, alignment=WD_ALIGN_PARAGRAPH.JUSTIFY, indent=True, size=14):
    paragraph = document.add_paragraph()
    paragraph.alignment = alignment
    paragraph.paragraph_format.first_line_indent = Cm(1.25) if indent else Cm(0)
    paragraph.paragraph_format.line_spacing = 1.5
    run = paragraph.add_run(text)
    run.font.name = "Times New Roman"
    run.font.size = Pt(size)
    run.font.bold = False
    run._element.rPr.rFonts.set(qn("w:eastAsia"), "Times New Roman")
    return paragraph


def add_section(document, text):
    paragraph = add_text(document, text.upper(), WD_ALIGN_PARAGRAPH.CENTER, False)
    paragraph.paragraph_format.space_before = Pt(12)
    paragraph.paragraph_format.space_after = Pt(6)
    return paragraph


def add_bullet(document, text):
    paragraph = add_text(document, "— " + text, WD_ALIGN_PARAGRAPH.JUSTIFY, False)
    paragraph.paragraph_format.left_indent = Cm(1.25)
    paragraph.paragraph_format.first_line_indent = Cm(0)


def add_figure(document, image_path, caption):
    paragraph = document.add_paragraph()
    paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
    paragraph.paragraph_format.first_line_indent = Cm(0)
    paragraph.paragraph_format.space_before = Pt(6)
    paragraph.paragraph_format.space_after = Pt(2)
    paragraph.add_run().add_picture(str(image_path), width=Inches(6.0))
    add_text(document, caption, WD_ALIGN_PARAGRAPH.CENTER, False, 12)


def add_table(document, rows):
    table = document.add_table(rows=0, cols=2)
    table.autofit = False
    table.columns[0].width = Cm(3.2)
    table.columns[1].width = Cm(12.8)
    for left, right in rows:
        cells = table.add_row().cells
        cells[0].width = Cm(3.2)
        cells[1].width = Cm(12.8)
        for cell, text in zip(cells, (left, right)):
            cell.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
            set_cell_shading(cell, "EAF0F6" if left == "Область" else "FFFFFF")
            cell.text = ""
            paragraph = cell.paragraphs[0]
            paragraph.paragraph_format.first_line_indent = Cm(0)
            paragraph.paragraph_format.line_spacing = 1.15
            run = paragraph.add_run(text)
            run.font.name = "Times New Roman"
            run.font.size = Pt(12)
            run.font.bold = False
            run._element.rPr.rFonts.set(qn("w:eastAsia"), "Times New Roman")
    document.add_paragraph()


def build_report():
    screenshot_paths = [
        ASSETS / "project-structure.png",
        ASSETS / "backend-architecture.png",
        ASSETS / "stage5-ai-ui.png",
    ]
    missing = [path for path in screenshot_paths if not path.is_file()]
    if missing:
        write_screenshot_pages()
        print("Сначала создайте снимки HTML-страниц и сохраните их как:")
        for path in missing:
            print(path)
        print("HTML-источники находятся в", ASSETS)
        return 2

    document = Document()
    configure_document(document)

    for line, size in [
        ("МИНИСТЕРСТВО НАУКИ И ВЫСШЕГО ОБРАЗОВАНИЯ РЕСПУБЛИКИ КАЗАХСТАН", 12),
        ("КАЗАХСКИЙ НАЦИОНАЛЬНЫЙ УНИВЕРСИТЕТ ИМЕНИ АЛЬ-ФАРАБИ", 14),
        ("КАФЕДРА ИНФОРМАЦИОННЫХ СИСТЕМ", 12),
    ]:
        add_text(document, line, WD_ALIGN_PARAGRAPH.CENTER, False, size)

    for _ in range(5):
        add_text(document, "", WD_ALIGN_PARAGRAPH.CENTER, False)
    add_text(document, "ОТЧЁТ", WD_ALIGN_PARAGRAPH.CENTER, False, 16)
    add_text(document, "о выполненной работе над дипломным проектом", WD_ALIGN_PARAGRAPH.CENTER, False, 14)
    add_text(document, "«Платформа моделирования и исполнения бизнес-процессов»", WD_ALIGN_PARAGRAPH.CENTER, False, 14)

    for _ in range(5):
        add_text(document, "", WD_ALIGN_PARAGRAPH.CENTER, False)
    add_text(document, "Выполнил: Нурсултан Оспанов", WD_ALIGN_PARAGRAPH.RIGHT, False)
    add_text(document, "КазНУ им. аль-Фараби", WD_ALIGN_PARAGRAPH.RIGHT, False)
    add_text(document, "Кафедра информационных систем", WD_ALIGN_PARAGRAPH.RIGHT, False)
    for _ in range(4):
        add_text(document, "", WD_ALIGN_PARAGRAPH.CENTER, False)
    add_text(document, "Алматы, 2026", WD_ALIGN_PARAGRAPH.CENTER, False)

    document.add_page_break()

    add_section(document, "Общие сведения")
    add_text(document, "Настоящий отчёт обобщает подготовленные материалы и программную основу дипломного проекта по созданию платформы моделирования и исполнения бизнес-процессов. Описаны требования и архитектура, API/DSL-контракты, разделение обязанностей двух участников, backend Flowable, React-интерфейс с BPMN-редактором и начальный конвейер AI-генерации черновиков.")
    add_text(document, "Фактические результаты отделены от дальнейших работ. Реальные процессы заказчика, результаты интервью, исходные измерения, проверка качества генерации на реальном провайдере и промышленное внедрение не заявляются: подтверждающих материалов в проекте нет.")

    add_section(document, "Цель и задачи")
    add_text(document, "Цель проекта — подготовить и развивать программную платформу, которая позволит моделировать бизнес-процессы, получать AI-черновик схемы, публиковать проверенную BPMN-диаграмму, запускать процессы и работать с назначенными задачами.")
    for item in [
        "сформировать предварительную спецификацию MVP и пользовательского сценария;",
        "зафиксировать архитектуру приложения, движка исполнения и хранения данных;",
        "описать REST API и JSON Schema для внутреннего DSL;",
        "создать серверный вертикальный срез для публикации BPMN, запуска экземпляров и выполнения назначенных задач;",
        "создать frontend с редактором BPMN, каталогом процессов, задачами и интеграцией с backend API;",
        "добавить ограниченный AI-конвейер: текстовое описание → JSON DSL → schema/semantic validation → BPMN draft;",
        "разделить обязанности двух участников и обозначить границы интеграции;",
        "проверить backend/frontend сборки и автоматические тесты, обозначить невыполненные интеграционные проверки.",
    ]:
        add_bullet(document, item)

    add_section(document, "Распределение работы")
    add_text(document, "Работа разделена по двум общим направлениям: программная часть находится в software/, проектные материалы — в documents/. Внутри документов сохранены планы участников и общие спецификации, чтобы разделение ответственности не разрывало единый контракт проекта.")
    add_table(document, [
        ("Участник", "Область ответственности и подготовленные результаты"),
        ("Программист 1", "Backend, Flowable, REST API, проверка JWT и tenant-изоляция, серверные тесты, интеграция и развёртывание."),
        ("Программист 2", "Пользовательские требования, UX, BPMN-редактор, каталог и задачи, UI для AI-черновика; динамические формы и аналитика остаются дальнейшей работой."),
        ("Совместно", "Выбор сценария MVP, согласование ролей, полей, API и DSL, проверка сквозного взаимодействия и уточнение требований по данным заказчика."),
    ])

    add_section(document, "Подготовленные материалы")
    for item in [
        "Базовая спецификация требований MVP, шаблон сбора AS-IS и методика измерения процесса. Данные реального заказчика и значения метрик остаются незаполненными до получения подтверждённых сведений.",
        "Архитектурное описание с компонентной схемой и логической ER-моделью Flowable.",
        "Контракт OpenAPI 3.1 для операций с определениями процессов, экземплярами и задачами.",
        "JSON Schema Draft 2020-12 для структуры DSL и синтетический пример данных.",
        "Backend на Spring Boot 3 и Flowable 7 с конфигурацией PostgreSQL, OAuth2 Resource Server и извлечением tenant_id из проверенного JWT.",
        "Frontend на React/TypeScript/Vite с bpmn-js, импортом/экспортом диаграммы, каталогом процессов, запуском экземпляров и Inbox.",
        "Backend AI draft endpoint: OpenAI-compatible provider, schema и semantic validation, ограниченная одна повторная генерация и трансляция DSL в BPMN.",
        "Документация для двух участников, синтетические сценарии оценки AI, описание текущего состояния и инструкции запуска.",
    ]:
        add_bullet(document, item)
    add_figure(document, screenshot_paths[0], "Рисунок 1 — Снимок визуализации структуры каталогов проекта")

    add_section(document, "Реализованная программная часть")
    add_text(document, "Серверная часть представляет собой начальный вертикальный срез, а не завершённую платформу. Реализованы операции публикации BPMN-определения, получения списка определений в tenant, запуска экземпляра процесса, просмотра назначенных текущему пользователю задач, завершения задачи и получения состояния экземпляра при наличии полномочий.")
    add_text(document, "Проверка доступа опирается на JWT: идентификатор tenant извлекается из claim tenant_id, а клиентский заголовок tenant не используется как основание для разрешения доступа. Просмотр задачи ограничен задачами, назначенными субъекту токена. Для ожидаемых ошибок предусмотрены явные ответы API.")
    add_text(document, "AI endpoint и операции публикации требуют scope process:write. Сгенерированный черновик не сохраняется и не публикуется автоматически: пользователь проверяет BPMN перед отдельным действием публикации.")
    add_figure(document, screenshot_paths[1], "Рисунок 2 — Снимок реализованной архитектурной границы backend")
    add_figure(document, screenshot_paths[2], "Рисунок 3 — Иллюстрация интерфейса AI-черновика BPMN")
    add_text(document, "Файл BPMN и тестовые описания являются синтетическими примерами и не описывают подтверждённый процесс организации.")

    add_section(document, "Проверка и ограничения")
    add_text(document, "Backend test suite на Java 17 завершился успешно: 9 тестов пройдены, PostgreSQL Testcontainers test пропущен из-за отсутствия Docker. Frontend TypeScript production build и Oxlint проходят. DSL schema совпадает с опубликованным контрактом; OpenAPI YAML и локальные ссылки $ref проверены.")
    add_text(document, "Целевая версия backend — Java 21; тесты на JDK 21 в этой среде не запускались. Не выполнен реальный запрос к AI provider: для генерации нужно отдельно запустить локальный Ollama/совместимый endpoint. Качество модели на синтетических сценариях пока не измерено.")
    add_text(document, "Не реализованы OIDC redirect/login, production Keycloak realm, динамические формы, сопоставление ролей user tasks с пользователями/группами, PWA и аналитика SLA. AI provider получает текстовое описание; до настройки политик следует использовать только синтетические или разрешённые обезличенные данные.")

    add_section(document, "Заключение")
    add_text(document, "Подготовлены требования и архитектурные материалы, backend API с Flowable, пользовательский интерфейс с BPMN-редактором и начальная реализация AI-генерации валидируемых черновиков. Публикация остаётся отдельным действием аналитика; системные ограничения и нерешённые вопросы отмечены в документации.")
    add_text(document, "Дальнейшие шаги: настроить и проверить AI provider, провести ручную оценку по синтетическим сценариям, согласовать реальные требования/доступы, настроить Keycloak и сопоставление ролей, затем выполнить тестирование на JDK 21 и PostgreSQL.")

    document.core_properties.title = "Общий отчёт о работе над дипломным проектом"
    document.core_properties.author = "Нурсултан Оспанов"
    document.core_properties.subject = "КазНУ им. аль-Фараби, кафедра информационных систем"
    for paragraph in document.paragraphs:
        for run in paragraph.runs:
            run.font.bold = False

    document.save(REPORT_PATH)
    print(f"Отчёт создан: {REPORT_PATH}")
    return 0


if __name__ == "__main__":
    write_screenshot_pages()
    if "--prepare-screenshots" in sys.argv:
        print(f"HTML-страницы для снимков созданы: {ASSETS}")
        raise SystemExit(0)
    raise SystemExit(build_report())
