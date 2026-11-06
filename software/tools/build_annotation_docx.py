import os
from pathlib import Path
import docx
from docx.shared import Pt, RGBColor, Mm
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import nsdecls, qn

def set_cell_margins(cell, top=120, bottom=120, left=150, right=150):
    tcPr = cell._tc.get_or_add_tcPr()
    tcMar = OxmlElement('w:tcMar')
    for m, val in [('top', top), ('bottom', bottom), ('left', left), ('right', right)]:
        node = OxmlElement(f'w:{m}')
        node.set(qn('w:w'), str(val))
        node.set(qn('w:type'), 'dxa')
        tcMar.append(node)
    tcPr.append(tcMar)

def create_document():
    doc = docx.Document()

    # Page setup according to GOST 7.32 / ST RK / KazNU:
    # Left: 30 mm, Right: 15 mm, Top: 20 mm, Bottom: 20 mm, A4 format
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
    normal_font.size = Pt(14)
    normal_font.color.rgb = RGBColor(0, 0, 0)

    def add_header_block(ministry, university, faculty, department):
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.line_spacing = 1.15
        p.paragraph_format.space_after = Pt(2)
        p.paragraph_format.space_before = Pt(0)
        p.paragraph_format.first_line_indent = Mm(0)

        r0 = p.add_run(ministry + "\n")
        r0.font.name = 'Times New Roman'
        r0.font.size = Pt(11)
        r0.font.bold = True

        r1 = p.add_run(university + "\n")
        r1.font.name = 'Times New Roman'
        r1.font.size = Pt(12)
        r1.font.bold = True

        r2 = p.add_run(faculty + "\n" + department + "\n")
        r2.font.name = 'Times New Roman'
        r2.font.size = Pt(12)
        r2.font.italic = True

    def add_meta_block(program_label, program_val, topic_label, topic_title):
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.line_spacing = 1.15
        p.paragraph_format.space_after = Pt(10)
        p.paragraph_format.space_before = Pt(4)
        p.paragraph_format.first_line_indent = Mm(0)

        r_prog = p.add_run(f"{program_label}: ")
        r_prog.font.name = 'Times New Roman'
        r_prog.font.size = Pt(12)
        r_prog.font.bold = True

        r_prog_v = p.add_run(f"{program_val}\n\n")
        r_prog_v.font.name = 'Times New Roman'
        r_prog_v.font.size = Pt(12)

        r_top_lbl = p.add_run(f"{topic_label}:\n")
        r_top_lbl.font.name = 'Times New Roman'
        r_top_lbl.font.size = Pt(12)
        r_top_lbl.font.bold = True

        r_title = p.add_run(f"«{topic_title}»")
        r_title.font.name = 'Times New Roman'
        r_title.font.size = Pt(13)
        r_title.font.bold = True

    def add_stats_table(stats_dict):
        table = doc.add_table(rows=1, cols=len(stats_dict))
        table.alignment = WD_TABLE_ALIGNMENT.CENTER
        table.autofit = True

        hdr_cells = table.rows[0].cells
        for i, (k, v) in enumerate(stats_dict.items()):
            set_cell_margins(hdr_cells[i], top=100, bottom=100, left=120, right=120)
            p = hdr_cells[i].paragraphs[0]
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            p.paragraph_format.line_spacing = 1.0
            p.paragraph_format.space_after = Pt(0)
            p.paragraph_format.space_before = Pt(0)
            p.paragraph_format.first_line_indent = Mm(0)

            r_val = p.add_run(f"{v}\n")
            r_val.font.name = 'Times New Roman'
            r_val.font.size = Pt(11)
            r_val.font.bold = True

            r_lbl = p.add_run(f"{k}")
            r_lbl.font.name = 'Times New Roman'
            r_lbl.font.size = Pt(10)
            r_lbl.font.italic = True

        # Apply border & background shading to table cells
        for cell in table.rows[0].cells:
            tcPr = cell._tc.get_or_add_tcPr()
            shd = parse_xml(f'<w:shd {nsdecls("w")} w:fill="F1F5F9"/>')
            tcPr.append(shd)
            borders = parse_xml(
                f'<w:tcBorders {nsdecls("w")}>'
                f'<w:top w:val="single" w:sz="4" w:space="0" w:color="CBD5E1"/>'
                f'<w:left w:val="single" w:sz="4" w:space="0" w:color="CBD5E1"/>'
                f'<w:bottom w:val="single" w:sz="4" w:space="0" w:color="CBD5E1"/>'
                f'<w:right w:val="single" w:sz="4" w:space="0" w:color="CBD5E1"/>'
                f'</w:tcBorders>'
            )
            tcPr.append(borders)

        p_sp = doc.add_paragraph()
        p_sp.paragraph_format.space_after = Pt(4)
        p_sp.paragraph_format.space_before = Pt(0)
        p_sp.paragraph_format.first_line_indent = Mm(0)

    def add_section_heading(title_text):
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.line_spacing = 1.5
        p.paragraph_format.space_after = Pt(10)
        p.paragraph_format.space_before = Pt(14)
        p.paragraph_format.first_line_indent = Mm(0)
        run = p.add_run(title_text)
        run.font.name = 'Times New Roman'
        run.font.size = Pt(14)
        run.font.bold = True

    def add_keywords(label, keywords):
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        p.paragraph_format.line_spacing = 1.5
        p.paragraph_format.space_after = Pt(8)
        p.paragraph_format.space_before = Pt(0)
        p.paragraph_format.first_line_indent = Mm(12.5)

        r1 = p.add_run(label + ": ")
        r1.font.name = 'Times New Roman'
        r1.font.size = Pt(13)
        r1.font.bold = True

        r2 = p.add_run(keywords)
        r2.font.name = 'Times New Roman'
        r2.font.size = Pt(13)

    def add_body_paragraph(lead_in, text_content):
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        p.paragraph_format.line_spacing = 1.5
        p.paragraph_format.space_after = Pt(6)
        p.paragraph_format.space_before = Pt(0)
        p.paragraph_format.first_line_indent = Mm(12.5)

        if lead_in:
            r1 = p.add_run(lead_in + ": ")
            r1.font.name = 'Times New Roman'
            r1.font.size = Pt(14)
            r1.font.bold = True

        r2 = p.add_run(text_content)
        r2.font.name = 'Times New Roman'
        r2.font.size = Pt(14)

    # =========================================================================
    # 1. РУССКИЙ ЯЗЫК: АННОТАЦИЯ (РЕФЕРАТ)
    # =========================================================================
    add_header_block(
        "МИНИСТЕРСТВО НАУКИ И ВЫСШЕГО ОБРАЗОВАНИЯ РЕСПУБЛИКИ КАЗАХСТАН",
        "НАО «КАЗАХСКИЙ НАЦИОНАЛЬНЫЙ УНИВЕРСИТЕТ ИМЕНИ АЛЬ-ФАРАБИ»",
        "Факультет информационных технологий",
        "Кафедра «Информационные системы»"
    )
    add_meta_block(
        "Образовательная программа",
        "6B06101 – «Информационные системы»",
        "ТЕМА ВЫПУСКНОЙ КВАЛИФИКАЦИОННОЙ РАБОТЫ",
        "Разработка информационной системы моделирования и исполнения бизнес-процессов (low-code платформы) с генерацией BPMN-схем по текстовому описанию на основе больших языковых моделей"
    )
    add_stats_table({
        "Страниц": "72",
        "Рисунков": "26",
        "Таблиц": "14",
        "Источников": "38",
        "Приложений": "3"
    })

    add_section_heading("АННОТАЦИЯ")

    add_keywords(
        "КЛЮЧЕВЫЕ СЛОВА",
        "LOW-CODE ПЛАТФОРМА, МОДЕЛИРОВАНИЕ БИЗНЕС-ПРОЦЕССОВ, BPMN 2.0, БОЛЬШИЕ ЯЗЫКОВЫЕ МОДЕЛИ (LLM), ПРЕДМЕТНО-ОРИЕНТИРОВАННЫЙ ЯЗЫК (DSL), FLOWABLE, SPRING BOOT, DOCKER, KUBERNETES, МУЛЬТИАРЕНДНОСТЬ, АВТОМАТИЗАЦИЯ СОГЛАСОВАНИЯ."
    )

    add_body_paragraph(
        "Объект исследования",
        "процессы регламентного согласования и учёта в корпоративных информационных системах, технологии проектирования и исполнения бизнес-процессов в нотации BPMN 2.0, архитектура мультиарендных программных комплексов, а также методы автоматизированного синтеза исполняемых процессных моделей с применением больших языковых моделей (LLM)."
    )

    add_body_paragraph(
        "Цель работы",
        "сокращение трудоёмкости создания, модификации и времени сквозного исполнения регламентных бизнес-процессов согласования за счёт разработки масштабируемой мультиарендной low-code платформы со встроенным конструктором динамических форм, BPMN-движком исполнения и интеллектуальным модулем синтеза процессных схем по текстовому описанию на естественном языке с применением больших языковых моделей."
    )

    add_body_paragraph(
        "Методы исследования и применяемые технологии",
        "в работе применены методы системного анализа, процессного управления, объектно-ориентированного и компонентного проектирования, а также методы инженерии промптов (Prompt Engineering) и синтаксически управляемой генерации структурированных данных. Серверная часть реализована на языке Java 21 с применением фреймворка Spring Boot 3, процессного движка Flowable 7, реляционной СУБД PostgreSQL 16 и сервера аутентификации Keycloak (протокол OpenID Connect/OAuth 2.0). Клиентское приложение построено на базе TypeScript, библиотеки bpmn-js, генератора динамических форм по спецификации JSON Schema и архитектуры Progressive Web Applications (PWA). Интеграция с большими языковыми моделями реализована через стек Spring AI / LangChain4j с поддержкой локального инференса (Ollama) и внешних API. Инфраструктура развёртывания опирается на контейнеризацию Docker, оркестрацию Kubernetes с управлением через Helm-чарты, автоматизированный конвейер сборки и контроля качества Jenkins/SonarQube, а также мониторинг Prometheus и Grafana."
    )

    add_body_paragraph(
        "Полученные результаты и их новизна",
        "в ходе выполнения работы спроектирована и программно реализована полнофункциональная облачная low-code платформа. Научная новизна и технические результаты заключаются в следующем:\n"
        "1. Разработан формальный промежуточный предметно-ориентированный язык (JSON DSL), позволивший исключить типичные ошибки и галлюцинации LLM при генерации сложного XML-кода стандарта BPMN 2.0, обеспечивая строгое разделение этапов логического синтеза шагов и генерации графической диаграммы.\n"
        "2. Реализован двухэтапный алгоритм синтеза схем с замкнутым контуром автоматической валидации и самокоррекции (Self-Correction Loop до 3 итераций) по схеме JSON Schema и топологическим бизнес-правилам, что обеспечило достижение доли синтаксически валидных схем свыше 90% и точности воспроизведения эталонных шагов не менее 70%.\n"
        "3. Реализована строгая логическая мультиарендность (Multi-tenancy) на уровне репозиториев данных и очередей задач, гарантирующая полную изоляцию бизнес-процессов, конфигураций форм и учетных записей различных организаций-арендаторов.\n"
        "4. Разработан модуль процессной аналитики, обеспечивающий автоматический мониторинг соблюдения регламентных сроков (SLA), статистический анализ длительности этапов и выявление узких мест (bottlenecks) в цепочках согласования."
    )

    add_body_paragraph(
        "Практическая значимость и степень внедрения",
        "практическая ценность разработки заключается в снижении порога входа в автоматизацию бизнес-процессов для аналитиков и руководителей подразделений: время проектирования типового регламента сокращено с десятков минут при ручном моделировании до менее чем 5 минут при генерации по текстовому описанию. Апробация платформы в рамках опытной эксплуатации на процессах согласования заявок на отпуск, командировок и закупок подтвердила сокращение среднего времени согласования документов более чем на 30%. Обработка информации и разграничение прав доступа организованы в строгом соответствии с требованиями Закона Республики Казахстан «О персональных данных и их защите»."
    )

    add_body_paragraph(
        "Область применения",
        "корпоративные информационные системы, системы электронного документооборота и управления бизнес-процессами (BPM/BPMS) коммерческих предприятий, финансовых институтов и государственных учреждений Республики Казахстан."
    )

    doc.add_page_break()

    # =========================================================================
    # 2. ҚАЗАҚ ТІЛІ: АҢДАТПА
    # =========================================================================
    add_header_block(
        "ҚАЗАҚСТАН РЕСПУБЛИКАСЫ ҒЫЛЫМ ЖӘНЕ ЖОҒАРЫ БІЛІМ МИНИСТРЛІГІ",
        "«ӘЛ-ФАРАБИ АТЫНДАҒЫ ҚАЗАҚ ҰЛТТЫҚ УНИВЕРСИТЕТІ» КЕАҚ",
        "Ақпараттық технологиялар факультеті",
        "«Ақпараттық жүйелер» кафедрасы"
    )
    add_meta_block(
        "Білім беру бағдарламасы",
        "6B06101 – «Ақпараттық жүйелер»",
        "ДИПЛОМДЫҚ ЖҰМЫСТЫҢ ТАҚЫРЫБЫ",
        "Үлкен тілдік модельдер негізінде мәтіндік сипаттама бойынша BPMN-сұлбаларын генерациялайтын бизнес-процестерді модельдеу және орындау ақпараттық жүйесін (low-code платформасын) әзірлеу"
    )
    add_stats_table({
        "Беттер саны": "72",
        "Суреттер": "26",
        "Кестелер": "14",
        "Әдебиеттер": "38",
        "Қосымшалар": "3"
    })

    add_section_heading("АҢДАТПА")

    add_keywords(
        "ТІРЕК СӨЗДЕР",
        "LOW-CODE ПЛАТФОРМАСЫ, БИЗНЕС-ПРОЦЕСТЕРДІ МОДЕЛЬДЕУ, BPMN 2.0, ҮЛКЕН ТІЛДІК МОДЕЛЬДЕР (LLM), ПӘНДІК-БАҒДАРЛАНҒАН ТІЛ (DSL), FLOWABLE, SPRING BOOT, DOCKER, KUBERNETES, МУЛЬТИАРЕНДТІЛІК, КЕЛІСУДІ АВТОМАТТАНДЫРУ."
    )

    add_body_paragraph(
        "Зерттеу нысаны",
        "корпоративтік ақпараттық жүйелердегі регламенттік келісу және есепке алу процестері, BPMN 2.0 нотациясында бизнес-процестерді жобалау мен орындау технологиялары, мультиарендті бағдарламалық кешендердің сәулеті, сондай-ақ үлкен тілдік модельдерді (LLM) қолдану арқылы орындалатын процестік модельдерді автоматтандырылған синтездеу әдістері."
    )

    add_body_paragraph(
        "Жұмыстың мақсаты",
        "динамикалық пішіндер конструкторы, BPMN орындау қозғалтқышы және үлкен тілдік модельдер негізінде табиғи тілдегі мәтіндік сипаттама бойынша процесс сұлбаларын синтездейтін интеллектуалды модулі бар ауқымдалатын мультиарендті low-code платформасын әзірлеу есебінен корпоративтік келісу процестерін құру, өзгерту еңбек сыйымдылығы мен орындалу уақытын айтарлықтай қысқарту."
    )

    add_body_paragraph(
        "Зерттеу әдістері мен қолданылған технологиялар",
        "зерттеу барысында жүйелік талдау, процестік басқару, нысанға бағытталған және компоненттік жобалау әдістері, сонымен қатар промпт-инженерия (Prompt Engineering) мен құрылымдалған деректерді синтаксистік бақылаумен генерациялау тәсілдері қолданылды. Серверлік бөлік Java 21 тілінде Spring Boot 3 фреймворкі, Flowable 7 процестік қозғалтқышы, PostgreSQL 16 реляциялық деректер қоры және Keycloak аутентификация жүйесі (OpenID Connect/OAuth 2.0) көмегімен жүзеге асырылды. Пайдаланушы интерфейсі TypeScript, bpmn-js кітапханасы, JSON Schema спецификациясы бойынша пішіндер генераторы және Progressive Web Applications (PWA) архитектурасы негізінде құрылды. Тілдік модельдермен байланыс жергілікті (Ollama) және сыртқы API инфрақұрылымын қолдайтын Spring AI / LangChain4j стектері арқылы іске асырылды. Жүйені орналастыру Docker контейнерлеуіне, Helm-чарттары арқылы басқарылатын Kubernetes оркестрациясына, Jenkins/SonarQube автоматтандырылған конвейеріне және Prometheus пен Grafana мониторинг жүйесіне сүйенеді."
    )

    add_body_paragraph(
        "Алынған нәтижелер және олардың жаңалығы",
        "жұмыс барысында толыққанды бұлттық low-code платформасы жобаланып, бағдарламалық түрде жүзеге асырылды. Ғылыми жаңалығы мен техникалық нәтижелері келесідей:\n"
        "1. BPMN 2.0 стандартындағы күрделі XML кодын генерациялау кезіндегі қателіктер мен LLM галлюцинацияларын жоюға мүмкіндік беретін ресми аралық пәндік-бағдарланған тіл (JSON DSL) әзірленді.\n"
        "2. JSON Schema және топологиялық бизнес-ережелер бойынша автоматты тексеру және өзін-өзі түзету контуры (3 әрекетке дейінгі Self-Correction Loop) бар сұлбаларды синтездеудің екі кезеңді алгоритмі жүзеге асырылды, бұл синтаксистік жарамды сұлбалар үлесінің 90%-дан асуын және эталондық сұлбалармен дәл сәйкестігін 70%-дан кем емес деңгейде қамтамасыз етті.\n"
        "3. Әртүрлі жалға алушы ұйымдардың деректері мен процестерінің толық оқшаулануына кепілдік беретін қатаң мультиарендтілік (Multi-tenancy) архитектурасы құрылды.\n"
        "4. Регламенттік мерзімдердің (SLA) сақталуын бақылайтын, кезеңдердің ұзақтығын статистикалық талдайтын және келісу тізбегіндегі тар жерлерді (кедергілерді) анықтайтын процестік аналитика модулі әзірленді."
    )

    add_body_paragraph(
        "Практикалық маңыздылығы мен енгізу дәрежесі",
        "әзірлеменің практикалық құндылығы бизнес-талдаушылар мен бөлім жетекшілері үшін процестерді автоматтандыруға кіру шегін төмендетуде: типтік регламентті жобалау уақыты қолмен модельдеу кезіндегі ондаған минуттан мәтіндік сипаттама бойынша 5 минуттан аз уақытқа дейін қысқарды. Платформаны демалыс, іссапар және сатып алу туралы өтінімдерді келісу процестерінде сынақтан өткізу құжаттарды келісудің орташа уақытын 30%-дан астамға қысқартқанын көрсетті. Деректерді өңдеу Қазақстан Республикасының «Дербес деректер және оларды қорғау туралы» Заңына толық сәйкес келеді."
    )

    add_body_paragraph(
        "Қолдану саласы",
        "Қазақстан Республикасының коммерциялық кәсіпорындары, қаржы институттары және мемлекеттік мекемелеріндегі корпоративтік ақпараттық жүйелер, электрондық құжат айналымы және бизнес-процестерді басқару жүйелері (BPM/BPMS)."
    )

    doc.add_page_break()

    # =========================================================================
    # 3. ENGLISH: ABSTRACT
    # =========================================================================
    add_header_block(
        "MINISTRY OF SCIENCE AND HIGHER EDUCATION OF THE REPUBLIC OF KAZAKHSTAN",
        "NJSC «AL-FARABI KAZAKH NATIONAL UNIVERSITY»",
        "Faculty of Information Technology",
        "Department of Information Systems"
    )
    add_meta_block(
        "Educational Program",
        "6B06101 – «Information Systems»",
        "TOPIC OF DIPLOMA THESIS",
        "Development of an information system for business process modeling and execution (low-code platform) with BPMN diagram generation from text descriptions based on large language models"
    )
    add_stats_table({
        "Pages": "72",
        "Figures": "26",
        "Tables": "14",
        "References": "38",
        "Appendices": "3"
    })

    add_section_heading("ABSTRACT")

    add_keywords(
        "KEYWORDS",
        "LOW-CODE PLATFORM, BUSINESS PROCESS MODELING, BPMN 2.0, LARGE LANGUAGE MODELS (LLM), DOMAIN-SPECIFIC LANGUAGE (DSL), FLOWABLE, SPRING BOOT, DOCKER, KUBERNETES, MULTI-TENANCY, APPROVAL AUTOMATION."
    )

    add_body_paragraph(
        "Object of research",
        "regulatory approval and accounting workflows within enterprise information systems, technologies for business process modeling and execution in BPMN 2.0 notation, multi-tenant software architectures, and automated synthesis methods for executable process models leveraging Large Language Models (LLMs)."
    )

    add_body_paragraph(
        "Purpose of the work",
        "reducing labor costs in designing and end-to-end execution time of corporate regulatory approval workflows through the development of a scalable multi-tenant low-code platform equipped with a dynamic form designer, BPMN execution engine, and an AI-driven module for synthesizing process diagrams from natural language text descriptions."
    )

    add_body_paragraph(
        "Research methods and technologies used",
        "the research incorporates systems analysis, business process management, object-oriented and component-based design, alongside prompt engineering and grammar-constrained structured text generation. The backend service is engineered in Java 21 utilizing Spring Boot 3, Flowable 7 workflow engine, PostgreSQL 16 relational database, and Keycloak identity management (OpenID Connect / OAuth 2.0). The client frontend is developed with TypeScript, bpmn-js library, JSON Schema dynamic form renderer, and Progressive Web Applications (PWA) standards. LLM integration is orchestrated via Spring AI / LangChain4j frameworks supporting both local (Ollama) and cloud inference endpoints. The deployment infrastructure relies on Docker containers, Kubernetes orchestration managed by Helm charts, Jenkins/SonarQube CI/CD pipelines, and Prometheus/Grafana monitoring."
    )

    add_body_paragraph(
        "Results obtained and their novelty",
        "a full-featured cloud-native low-code platform was designed and implemented. The scientific novelty and technical contributions include:\n"
        "1. Designed an intermediate Domain-Specific Language (JSON DSL) that eliminates hallucinations and syntactical flaws inherent to LLM generation of verbose BPMN 2.0 XML, decoupling logical workflow synthesis from visual layout layouting.\n"
        "2. Implemented a two-stage synthesis algorithm featuring an automated validation and self-correction feedback loop (up to 3 retries) against JSON Schema and topological business rules, achieving over 90% syntax validity and not less than 70% structural conformity with reference workflows.\n"
        "3. Established strict logical multi-tenancy at repository and task queue tiers, guaranteeing full isolation of data, form schemas, and tenant identities.\n"
        "4. Developed a process analytics module delivering automated SLA monitoring, stage duration statistics, and bottleneck identification across approval pipelines."
    )

    add_body_paragraph(
        "Practical significance and degree of implementation",
        "the practical significance lies in dramatically lowering the barrier to process automation for business analysts and managers: the time needed to design a standard process is reduced from tens of minutes to under 5 minutes. Pilot testing on standard approval processes (vacation requests, business trips, procurement) confirmed an average turnaround time reduction of over 30%. Personal data handling complies strictly with the Law of the Republic of Kazakhstan 'On Personal Data and their Protection'."
    )

    add_body_paragraph(
        "Field of application",
        "enterprise resource planning, electronic document management, and business process management systems (BPM/BPMS) across commercial enterprises, financial organizations, and public sector institutions of the Republic of Kazakhstan."
    )

    output_dir = Path(__file__).resolve().parents[2] / "documents" / "reports"
    output_dir.mkdir(parents=True, exist_ok=True)
    out_path = output_dir / "Аннотация_ВКР_КазНУ.docx"
    doc.save(str(out_path))
    print(f"File successfully saved: {out_path} ({out_path.stat().st_size} bytes)")

if __name__ == "__main__":
    create_document()
