# -*- coding: utf-8 -*-
"""
Генератор курсовой работы — ToolDrive
СТИ МИСИС 2026, специальность 09.02.07
"""
import os
from docx import Document
from docx.shared import Pt, Cm, Inches, RGBColor, Emu
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.section import WD_ORIENT
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

BASE = r"C:\Users\Ernesto\Desktop\Ананас"
DIAG = os.path.join(BASE, "diagrams")
SCRN = os.path.join(BASE, "screenshots")
OUT = os.path.join(BASE, "Курсовая_работа_Ходотаев_РД.docx")

# === Данные ===
STUDENT = "Ходотаев Роман Дмитриевич"
THEME = "Проектирование информационной системы для автоматизации аренды строительной техники и профессионального оборудования"
SUPERVISOR = "Кубанева Екатерина Александровна"
GROUP = "ИСП-23-2"
YEAR = "2026"

doc = Document()

# ================================================================
# СТИЛИ
# ================================================================
style_normal = doc.styles['Normal']
style_normal.font.name = 'Times New Roman'
style_normal.font.size = Pt(12)
style_normal.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
style_normal.paragraph_format.first_line_indent = Cm(1.25)
style_normal.paragraph_format.space_before = Pt(0)
style_normal.paragraph_format.space_after = Pt(0)
style_normal.paragraph_format.line_spacing = 1.0

rPr = style_normal.element.get_or_add_rPr()
rFonts = rPr.find(qn('w:rFonts'))
if rFonts is None:
    rFonts = OxmlElement('w:rFonts')
    rPr.append(rFonts)
rFonts.set(qn('w:eastAsia'), 'Times New Roman')

style_h1 = doc.styles['Heading 1']
style_h1.font.name = 'Times New Roman'
style_h1.font.size = Pt(14)
style_h1.font.bold = True
style_h1.font.color.rgb = RGBColor(0, 0, 0)
style_h1.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.CENTER
style_h1.paragraph_format.first_line_indent = Cm(0)
style_h1.paragraph_format.space_before = Pt(12)
style_h1.paragraph_format.space_after = Pt(6)
style_h1.paragraph_format.page_break_before = True

style_h2 = doc.styles['Heading 2']
style_h2.font.name = 'Times New Roman'
style_h2.font.size = Pt(14)
style_h2.font.bold = True
style_h2.font.color.rgb = RGBColor(0, 0, 0)
style_h2.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.LEFT
style_h2.paragraph_format.first_line_indent = Cm(0)
style_h2.paragraph_format.space_before = Pt(12)
style_h2.paragraph_format.space_after = Pt(6)
style_h2.paragraph_format.page_break_before = False

# Стиль нумерованного списка
style_list_num = doc.styles['List Number']
style_list_num.font.name = 'Times New Roman'
style_list_num.font.size = Pt(12)
style_list_num.paragraph_format.space_before = Pt(0)
style_list_num.paragraph_format.space_after = Pt(0)
style_list_num.paragraph_format.line_spacing = 1.0
style_list_num.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
rPr_ln = style_list_num.element.get_or_add_rPr()
rFonts_ln = rPr_ln.find(qn('w:rFonts'))
if rFonts_ln is None:
    rFonts_ln = OxmlElement('w:rFonts')
    rPr_ln.append(rFonts_ln)
rFonts_ln.set(qn('w:eastAsia'), 'Times New Roman')

# Поля страницы
for section in doc.sections:
    section.top_margin = Cm(2)
    section.bottom_margin = Cm(2)
    section.left_margin = Cm(3)
    section.right_margin = Cm(1.5)

# ================================================================
# ВСПОМОГАТЕЛЬНЫЕ ФУНКЦИИ
# ================================================================
fig_counter = [0]

def add_para(text, bold=False, italic=False, alignment=None, indent=True, size=12, spacing_after=0):
    p = doc.add_paragraph()
    if not indent:
        p.paragraph_format.first_line_indent = Cm(0)
    if alignment:
        p.alignment = alignment
    run = p.add_run(text)
    run.font.name = 'Times New Roman'
    run.font.size = Pt(size)
    run.bold = bold
    run.italic = italic
    if spacing_after:
        p.paragraph_format.space_after = Pt(spacing_after)
    return p

def add_figure(image_path, caption, width=Inches(5.5)):
    fig_counter[0] += 1
    num = fig_counter[0]
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.first_line_indent = Cm(0)
    if os.path.exists(image_path):
        run = p.add_run()
        run.add_picture(image_path, width=width)
    else:
        run = p.add_run(f"[Изображение не найдено: {os.path.basename(image_path)}]")
        run.font.color.rgb = RGBColor(255, 0, 0)

    cap = doc.add_paragraph()
    cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
    cap.paragraph_format.first_line_indent = Cm(0)
    cap.paragraph_format.space_after = Pt(6)
    r = cap.add_run(f"Рисунок {num} — {caption}")
    r.font.name = 'Times New Roman'
    r.font.size = Pt(12)
    r.italic = True
    return num

def add_table(headers, rows, col_widths=None):
    table = doc.add_table(rows=1 + len(rows), cols=len(headers))
    table.style = 'Table Grid'
    table.alignment = WD_TABLE_ALIGNMENT.CENTER

    for i, h in enumerate(headers):
        cell = table.rows[0].cells[i]
        cell.text = ''
        p = cell.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.first_line_indent = Cm(0)
        run = p.add_run(h)
        run.font.name = 'Times New Roman'
        run.font.size = Pt(11)
        run.bold = True
        # Shading
        shading = OxmlElement('w:shd')
        shading.set(qn('w:fill'), 'D9E2F3')
        shading.set(qn('w:val'), 'clear')
        cell._element.get_or_add_tcPr().append(shading)

    for r_idx, row in enumerate(rows):
        for c_idx, val in enumerate(row):
            cell = table.rows[r_idx + 1].cells[c_idx]
            cell.text = ''
            p = cell.paragraphs[0]
            p.paragraph_format.first_line_indent = Cm(0)
            run = p.add_run(str(val))
            run.font.name = 'Times New Roman'
            run.font.size = Pt(10)

    if col_widths:
        for i, w in enumerate(col_widths):
            for row in table.rows:
                row.cells[i].width = Cm(w)

    doc.add_paragraph()  # spacing
    return table

def add_db_table(name, fields):
    """fields: list of (field_name, type, constraints, description)"""
    add_para(f"Таблица {name}:", bold=True, spacing_after=4)
    headers = ['Поле', 'Тип', 'Ограничения', 'Описание']
    add_table(headers, fields, col_widths=[3.5, 3.5, 3.5, 6.0])

def add_toc():
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.first_line_indent = Cm(0)
    run = p.add_run('СОДЕРЖАНИЕ')
    run.bold = True
    run.font.size = Pt(14)
    run.font.name = 'Times New Roman'

    p2 = doc.add_paragraph()
    p2.paragraph_format.first_line_indent = Cm(0)
    fldChar1 = OxmlElement('w:fldChar')
    fldChar1.set(qn('w:fldCharType'), 'begin')
    instrText = OxmlElement('w:instrText')
    instrText.set(qn('xml:space'), 'preserve')
    instrText.text = 'TOC \\o "1-2" \\h \\z \\u'
    fldChar2 = OxmlElement('w:fldChar')
    fldChar2.set(qn('w:fldCharType'), 'separate')
    fldChar3 = OxmlElement('w:fldChar')
    fldChar3.set(qn('w:fldCharType'), 'end')

    run2 = p2.add_run()
    run2._element.append(fldChar1)
    run2._element.append(instrText)
    run2._element.append(fldChar2)
    run3 = p2.add_run('(Нажмите ПКМ -> Обновить поле для генерации содержания)')
    run3.font.color.rgb = RGBColor(128, 128, 128)
    run3.font.size = Pt(10)
    run4 = p2.add_run()
    run4._element.append(fldChar3)

def add_page_numbers():
    """Add page numbers at bottom center starting from page 2."""
    for section in doc.sections:
        footer = section.footer
        footer.is_linked_to_previous = False
        p = footer.paragraphs[0] if footer.paragraphs else footer.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.first_line_indent = Cm(0)

        fldChar1 = OxmlElement('w:fldChar')
        fldChar1.set(qn('w:fldCharType'), 'begin')
        instrText = OxmlElement('w:instrText')
        instrText.set(qn('xml:space'), 'preserve')
        instrText.text = 'PAGE'
        fldChar2 = OxmlElement('w:fldChar')
        fldChar2.set(qn('w:fldCharType'), 'separate')
        fldChar3 = OxmlElement('w:fldChar')
        fldChar3.set(qn('w:fldCharType'), 'end')

        run = p.add_run()
        run.font.name = 'Times New Roman'
        run.font.size = Pt(12)
        run._element.append(fldChar1)
        run._element.append(instrText)
        run._element.append(fldChar2)
        r2 = p.add_run()
        r2._element.append(fldChar3)

# ================================================================
# [1/8] ТИТУЛЬНЫЙ ЛИСТ
# ================================================================
print("[1/8] Title page + TOC...")

# Suppress page number on title page
section = doc.sections[0]
section.different_first_page_header_footer = True

for _ in range(2):
    add_para('', indent=False)

add_para('МИНИСТЕРСТВО НАУКИ И ВЫСШЕГО ОБРАЗОВАНИЯ', bold=True, alignment=WD_ALIGN_PARAGRAPH.CENTER, indent=False, size=12)
add_para('РОССИЙСКОЙ ФЕДЕРАЦИИ', bold=True, alignment=WD_ALIGN_PARAGRAPH.CENTER, indent=False, size=12)
add_para('', indent=False)
add_para('Старооскольский технологический институт им. А.А. Угарова', alignment=WD_ALIGN_PARAGRAPH.CENTER, indent=False, size=12)
add_para('(филиал) федерального государственного автономного', alignment=WD_ALIGN_PARAGRAPH.CENTER, indent=False, size=12)
add_para('образовательного учреждения высшего образования', alignment=WD_ALIGN_PARAGRAPH.CENTER, indent=False, size=12)
add_para('«Национальный исследовательский технологический университет «МИСИС»', alignment=WD_ALIGN_PARAGRAPH.CENTER, indent=False, size=12)
add_para('', indent=False)
add_para('Оскольский политехнический колледж', alignment=WD_ALIGN_PARAGRAPH.CENTER, indent=False, size=12)

for _ in range(3):
    add_para('', indent=False)

add_para('КУРСОВАЯ РАБОТА', bold=True, alignment=WD_ALIGN_PARAGRAPH.CENTER, indent=False, size=16)
add_para('', indent=False)
add_para('по ПМ.05 Проектирование и разработка информационных систем', alignment=WD_ALIGN_PARAGRAPH.CENTER, indent=False, size=12)
add_para('', indent=False)
add_para(f'Тема: «{THEME}»', bold=True, alignment=WD_ALIGN_PARAGRAPH.CENTER, indent=False, size=12)

for _ in range(4):
    add_para('', indent=False)

add_para(f'Выполнил: обучающийся группы {GROUP}', alignment=WD_ALIGN_PARAGRAPH.RIGHT, indent=False, size=12)
add_para(f'{STUDENT}', alignment=WD_ALIGN_PARAGRAPH.RIGHT, indent=False, size=12)
add_para('', indent=False)
add_para(f'Руководитель: {SUPERVISOR}', alignment=WD_ALIGN_PARAGRAPH.RIGHT, indent=False, size=12)

for _ in range(4):
    add_para('', indent=False)

add_para(f'Старый Оскол {YEAR}', alignment=WD_ALIGN_PARAGRAPH.CENTER, indent=False, size=12)

# New page for TOC
doc.add_page_break()
add_toc()

# ================================================================
# [2/8] ВВЕДЕНИЕ
# ================================================================
print("[2/8] Introduction...")

h = doc.add_heading('ВВЕДЕНИЕ', level=1)

add_para(
    'В современных условиях стремительного развития строительной отрасли '
    'и рынка аренды специализированной техники возникает объективная потребность '
    'в автоматизации процессов учёта, контроля и управления арендными операциями. '
    'Ручное ведение документации, учёт оборудования в таблицах и бумажных журналах '
    'не обеспечивают необходимой оперативности, приводят к ошибкам, потере данных '
    'и снижению эффективности работы организации. Внедрение информационных систем '
    'позволяет существенно повысить прозрачность бизнес-процессов, сократить время '
    'на выполнение рутинных операций и минимизировать человеческий фактор.'
)

add_para(
    'Актуальность темы обусловлена ростом объёмов строительства в Российской Федерации, '
    'увеличением парка арендуемой техники и усложнением логистических задач, связанных '
    'с планированием загруженности оборудования, расчётом стоимости аренды и контролем '
    'сроков возврата. Компании, занимающиеся арендой строительной техники, нуждаются '
    'в надёжных программных средствах, которые обеспечат автоматизацию полного цикла '
    'аренды — от оформления заявки до формирования аналитических отчётов.'
)

add_para(
    'Целью курсовой работы является проектирование и разработка информационной системы '
    'для автоматизации процесса аренды строительной техники и профессионального оборудования.'
)

add_para('Для достижения поставленной цели необходимо решить следующие задачи:')

tasks = [
    'построить модель бизнес-процессов предприятия по аренде техники и выявить точки автоматизации;',
    'разработать схему базы данных с механизмом каскадного управления статусами (техника — аренда);',
    'создать модульную архитектуру десктоп-приложения с независимой навигацией по ролям;',
    'реализовать автоматический расчёт стоимости аренды и систему контроля сроков возврата техники;',
    'обеспечить безопасность данных через криптографическое хеширование паролей и разграничение прав на уровне интерфейса.'
]
for task in tasks:
    doc.add_paragraph(task, style='List Number')

add_para(
    'Объектом исследования является процесс учёта и управления арендой строительной '
    'техники в коммерческой организации.'
)

add_para(
    'Предметом исследования является информационная система автоматизации арендных '
    'операций, обеспечивающая ведение каталога техники, базы клиентов, оформление '
    'аренды и формирование отчётности.'
)

add_para(
    'В процессе выполнения работы использованы следующие методы исследования: '
    'анализ предметной области, моделирование бизнес-процессов с использованием '
    'языка UML, объектно-ориентированное проектирование, тестирование программного '
    'обеспечения.'
)

add_para(
    'Для реализации информационной системы выбран следующий стек технологий: '
    'язык программирования C#, платформа .NET 8, фреймворк WPF (Windows Presentation '
    'Foundation) для создания графического интерфейса, Entity Framework Core 8 в качестве '
    'ORM, СУБД PostgreSQL 16 для хранения данных, библиотека BCrypt.Net для хеширования '
    'паролей, OxyPlot для визуализации отчётов. Архитектурный паттерн — MVVM '
    '(Model-View-ViewModel).'
)

add_para(
    'Курсовая работа состоит из введения, двух глав (теоретической и практической), '
    'заключения, списка использованных источников и трёх приложений. В первой главе '
    'выполнен анализ предметной области, обзор аналогов, проектирование системы с помощью '
    'UML-диаграмм. Во второй главе описана разработка базы данных, программных модулей '
    'и меры информационной безопасности.'
)

# ================================================================
# [3/8] ГЛАВА 1 — ТЕОРЕТИЧЕСКАЯ ЧАСТЬ
# ================================================================
print("[3/8] Chapter 1 - Theory...")

doc.add_heading('1 ТЕОРЕТИЧЕСКАЯ ЧАСТЬ', level=1)

# --- 1.1 ---
doc.add_heading('1.1 Анализ предметной области и постановка задач', level=2)

add_para(
    'Аренда строительной техники представляет собой бизнес-процесс, при котором '
    'арендодатель предоставляет клиенту (физическому или юридическому лицу) во временное '
    'пользование специализированное оборудование — экскаваторы, бульдозеры, краны, '
    'погрузчики, электроинструмент, сварочное оборудование и компрессоры. Основными '
    'участниками процесса являются:'
)

participants = [
    ('Арендодатель (компания)', 'владеет парком техники, обеспечивает обслуживание, ведёт учёт'),
    ('Клиенты', 'физические и юридические лица, заключающие договоры аренды'),
    ('Сотрудники', 'выполняют операции в системе в зависимости от роли (Admin, Manager, Operator)'),
]
for name, desc in participants:
    p = doc.add_paragraph()
    p.paragraph_format.first_line_indent = Cm(1.25)
    r1 = p.add_run(f'{name} — ')
    r1.font.name = 'Times New Roman'
    r1.font.size = Pt(12)
    r1.bold = True
    r2 = p.add_run(desc + '.')
    r2.font.name = 'Times New Roman'
    r2.font.size = Pt(12)

add_para(
    'Типовой бизнес-процесс аренды включает следующие этапы: регистрация клиента '
    'в системе, выбор доступной техники из каталога, указание сроков аренды, автоматический '
    'расчёт стоимости на основе суточной ставки, оформление аренды с изменением статуса '
    'техники, контроль сроков, завершение или отмена аренды с возвратом техники '
    'в статус «Доступна».'
)

add_para(
    'Для обоснования разработки собственной системы был проведён обзор существующих '
    'программных решений в области автоматизации аренды техники. Рассмотрены три аналога:',
    spacing_after=6
)

# Comparison table
add_table(
    ['Критерий', '1С:Аренда', 'Renty', 'ToolDrive'],
    [
        ['Платформа', 'Windows (1С)', 'Web (SaaS)', 'Windows (WPF)'],
        ['Стоимость', 'От 15 000 руб./мес.', 'От 5 000 руб./мес.', 'Бесплатно (собственная)'],
        ['Ролевая модель', 'Есть (настраиваемая)', 'Ограниченная', '3 роли (Admin/Manager/Operator)'],
        ['Офлайн-работа', 'Да', 'Нет (облако)', 'Да (PostgreSQL)'],
        ['Отчёты', 'Развитые', 'Базовые', '4 вида отчётов + графики'],
        ['Интеграция', '1С экосистема', 'API', 'Нет (standalone)'],
        ['Настройка', 'Сложная', 'Простая', 'Среднее (исходный код)'],
        ['Безопасность', 'Встроенная', 'Облачная', 'BCrypt + RBAC'],
    ],
    col_widths=[3.5, 3.5, 3.5, 5.5]
)

add_para(
    'Анализ показал, что существующие решения либо требуют значительных финансовых '
    'затрат (1С:Аренда), либо не обеспечивают необходимой гибкости и безопасности (Renty). '
    'Разработка собственной информационной системы позволяет полностью адаптировать '
    'функционал под потребности конкретной организации, обеспечить контроль исходного '
    'кода и отсутствие зависимости от внешних сервисов.'
)

add_para('Функциональные требования к системе:', bold=True)
func_reqs = [
    'Авторизация пользователей с верификацией пароля (BCrypt)',
    'Ролевая модель доступа: Администратор, Менеджер, Оператор',
    'CRUD-операции над каталогом техники с фильтрацией по категории и статусу',
    'Управление клиентской базой (физические и юридические лица)',
    'Оформление аренды с автоматическим расчётом стоимости и контролем статусов',
    'Формирование аналитических отчётов (активные аренды, выручка, загруженность, топ клиентов)',
    'Управление учётными записями пользователей (только для администратора)',
]
for req in func_reqs:
    doc.add_paragraph(f'{req}.', style='List Number')

add_para('Нефункциональные требования:', bold=True)
nfunc_reqs = [
    'Время отклика интерфейса — не более 2 секунд при типовых операциях',
    'Корректная работа при одновременном доступе нескольких пользователей к БД',
    'Хранение паролей исключительно в виде BCrypt-хешей (cost factor 11)',
    'Защита от SQL-инъекций посредством параметризованных запросов EF Core',
    'Удобный и интуитивно понятный интерфейс с тёмной темой оформления',
]
for req in nfunc_reqs:
    doc.add_paragraph(f'{req}.', style='List Number')

add_para(
    'Обоснование выбора технологий. В качестве платформы выбран .NET 8 — '
    'современная кроссплатформенная среда разработки от Microsoft с долгосрочной '
    'поддержкой (LTS). Для создания графического интерфейса использован WPF (Windows '
    'Presentation Foundation), обеспечивающий декларативное описание интерфейса '
    'в XAML и поддержку паттерна MVVM. В качестве СУБД выбран PostgreSQL 16 — '
    'свободная объектно-реляционная система управления базами данных, '
    'отличающаяся высокой надёжностью, расширяемостью и соответствием стандартам SQL. '
    'Взаимодействие с базой данных осуществляется через Entity Framework Core 8 — '
    'ORM от Microsoft, поддерживающий подход Database First и миграции. '
    'Для безопасного хранения паролей используется библиотека BCrypt.Net-Next, '
    'реализующая алгоритм bcrypt с настраиваемым фактором сложности.'
)

# --- 1.2 ---
doc.add_heading('1.2 Моделирование и проектирование системы', level=2)

add_para(
    'На этапе проектирования информационной системы были разработаны UML-диаграммы, '
    'позволяющие формализовать функциональные возможности системы, взаимодействие '
    'компонентов и структуру данных.'
)

# Use Case
add_para(
    'Диаграмма вариантов использования (Use Case) отображает функциональные '
    'возможности системы с точки зрения трёх категорий пользователей. Администратор '
    'имеет полный доступ ко всем операциям, включая управление пользователями '
    'и назначение ролей. Менеджер может работать с техникой, клиентами, арендой '
    'и отчётами, но не имеет доступа к управлению пользователями. Оператор '
    'ограничен просмотром каталога, клиентов и созданием аренд.',
    spacing_after=6
)
add_figure(os.path.join(DIAG, "use_case.png"), "Диаграмма вариантов использования", width=Inches(5.5))

# Sequence
add_para(
    'Диаграмма последовательности описывает взаимодействие компонентов системы '
    'при выполнении ключевого сценария — оформления новой аренды. Пользователь '
    'инициирует процесс нажатием кнопки «НОВАЯ АРЕНДА», после чего ViewModel '
    'создаёт диалоговое окно, загружает списки клиентов и доступной техники '
    'из базы данных. Пользователь выбирает клиента, технику и даты, система '
    'автоматически рассчитывает стоимость. При сохранении выполняется запись '
    'аренды в БД и обновление статуса техники на «В аренде».',
    spacing_after=6
)
add_figure(os.path.join(DIAG, "sequence_auth.png"), "Диаграмма последовательности: оформление аренды", width=Inches(5.5))

# Activity
add_para(
    'Диаграмма деятельности отображает алгоритм авторизации пользователя '
    'в системе ToolDrive. Процесс включает многоуровневую проверку: заполненность '
    'полей, наличие пользователя в БД, активность аккаунта (не заблокирован) '
    'и верификацию пароля через BCrypt.Verify(). При успешной проверке создаётся '
    'сессия через AppSession, обновляется время последнего входа и открывается '
    'главное окно с навигацией, соответствующей роли пользователя.',
    spacing_after=6
)
add_figure(os.path.join(DIAG, "activity_auth.png"), "Диаграмма деятельности: авторизация пользователя", width=Inches(4.5))

# ER
add_para(
    'ER-диаграмма (Entity-Relationship) представляет структуру базы данных '
    'информационной системы. База данных ToolDrive состоит из 7 связанных таблиц, '
    'приведённых к третьей нормальной форме (3НФ). Справочные таблицы (roles, '
    'categories, equipment_statuses, rental_statuses) хранят нормативные значения. '
    'Основные таблицы (users, clients, equipment, rentals) содержат '
    'бизнес-данные. Все связи реализованы через внешние ключи с обеспечением '
    'ссылочной целостности.',
    spacing_after=6
)
add_figure(os.path.join(DIAG, "erd.png"), "ER-диаграмма базы данных", width=Inches(6.0))

# Class Diagram
add_para(
    'Диаграмма классов отображает архитектуру приложения в соответствии '
    'с паттерном MVVM. Пакет Models содержит 8 классов-сущностей, '
    'соответствующих таблицам БД. Пакет ViewModels включает 7 классов, '
    'наследующих от BaseViewModel (реализует INotifyPropertyChanged), '
    'каждый из которых инкапсулирует бизнес-логику соответствующей страницы. '
    'Класс RelayCommand реализует интерфейс ICommand для привязки действий '
    'к элементам интерфейса. Статический класс AppSession управляет сессией '
    'пользователя и предоставляет свойства для проверки ролей.',
    spacing_after=6
)
add_figure(os.path.join(DIAG, "class_diagram.png"), "Диаграмма классов системы ToolDrive", width=Inches(6.0))

# ================================================================
# [4/8] ГЛАВА 2 — ПРАКТИЧЕСКАЯ ЧАСТЬ
# ================================================================
print("[4/8] Chapter 2 - Practice...")

doc.add_heading('2 ПРАКТИЧЕСКАЯ ЧАСТЬ', level=1)

# --- 2.1 ---
doc.add_heading('2.1 Разработка базы данных', level=2)

add_para(
    'База данных информационной системы ToolDrive реализована в СУБД PostgreSQL 16. '
    'Структура базы данных приведена к третьей нормальной форме (3НФ), что обеспечивает '
    'минимизацию избыточности данных и предотвращение аномалий обновления. '
    'База данных содержит 7 таблиц, 6 индексов для оптимизации запросов '
    'и ограничения целостности (CHECK, UNIQUE, NOT NULL, FOREIGN KEY).'
)

add_para('Описание таблиц базы данных:', bold=True, spacing_after=6)

add_db_table('roles (Роли пользователей)', [
    ['id', 'SERIAL', 'PRIMARY KEY', 'Уникальный идентификатор'],
    ['name', 'VARCHAR(50)', 'NOT NULL, UNIQUE', 'Название роли (Admin/Manager/Operator)'],
])

add_db_table('users (Пользователи)', [
    ['id', 'SERIAL', 'PRIMARY KEY', 'Уникальный идентификатор'],
    ['login', 'VARCHAR(100)', 'NOT NULL, UNIQUE', 'Логин для входа'],
    ['password_hash', 'VARCHAR(255)', 'NOT NULL', 'BCrypt-хеш пароля (cost=11)'],
    ['full_name', 'VARCHAR(200)', 'NOT NULL', 'ФИО пользователя'],
    ['role_id', 'INT', 'FK -> roles(id)', 'Роль пользователя'],
    ['is_active', 'BOOLEAN', 'NOT NULL, DEFAULT TRUE', 'Флаг активности аккаунта'],
    ['last_login_at', 'TIMESTAMP', 'NULL', 'Дата и время последнего входа'],
    ['created_at', 'TIMESTAMP', 'DEFAULT NOW()', 'Дата создания записи'],
])

add_db_table('categories (Категории техники)', [
    ['id', 'SERIAL', 'PRIMARY KEY', 'Уникальный идентификатор'],
    ['name', 'VARCHAR(100)', 'NOT NULL, UNIQUE', 'Наименование категории'],
])

add_db_table('equipment_statuses (Статусы техники)', [
    ['id', 'SERIAL', 'PRIMARY KEY', 'Уникальный идентификатор'],
    ['name', 'VARCHAR(50)', 'NOT NULL, UNIQUE', 'Статус (Доступна/В аренде/На обслуживании)'],
])

add_db_table('equipment (Техника и оборудование)', [
    ['id', 'SERIAL', 'PRIMARY KEY', 'Уникальный идентификатор'],
    ['name', 'VARCHAR(200)', 'NOT NULL', 'Наименование техники'],
    ['category_id', 'INT', 'FK -> categories(id)', 'Категория техники'],
    ['description', 'TEXT', 'NULL', 'Описание характеристик'],
    ['daily_rate', 'NUMERIC(10,2)', 'NOT NULL, CHECK > 0', 'Суточная ставка аренды (руб.)'],
    ['status_id', 'INT', 'FK -> equipment_statuses(id)', 'Текущий статус'],
    ['created_at', 'TIMESTAMP', 'DEFAULT NOW()', 'Дата добавления'],
])

add_db_table('clients (Клиенты)', [
    ['id', 'SERIAL', 'PRIMARY KEY', 'Уникальный идентификатор'],
    ['full_name', 'VARCHAR(200)', 'NOT NULL', 'ФИО / Наименование организации'],
    ['phone', 'VARCHAR(20)', 'NULL', 'Телефон'],
    ['email', 'VARCHAR(150)', 'NULL', 'Электронная почта'],
    ['passport_data', 'VARCHAR(100)', 'NULL', 'Паспортные данные (для физ. лиц)'],
    ['client_type', 'VARCHAR(20)', 'NOT NULL, CHECK', 'Тип: physical / legal'],
    ['company_name', 'VARCHAR(200)', 'NULL', 'Название компании (для юр. лиц)'],
    ['created_at', 'TIMESTAMP', 'DEFAULT NOW()', 'Дата регистрации'],
])

add_db_table('rental_statuses (Статусы аренды)', [
    ['id', 'SERIAL', 'PRIMARY KEY', 'Уникальный идентификатор'],
    ['name', 'VARCHAR(50)', 'NOT NULL, UNIQUE', 'Статус (Активна/Завершена/Отменена)'],
])

add_db_table('rentals (Аренда)', [
    ['id', 'SERIAL', 'PRIMARY KEY', 'Уникальный идентификатор'],
    ['client_id', 'INT', 'FK -> clients(id)', 'Клиент-арендатор'],
    ['equipment_id', 'INT', 'FK -> equipment(id)', 'Арендуемая техника'],
    ['start_date', 'DATE', 'NOT NULL', 'Дата начала аренды'],
    ['end_date', 'DATE', 'NOT NULL, CHECK >= start', 'Дата окончания аренды'],
    ['total_cost', 'NUMERIC(12,2)', 'NOT NULL, CHECK >= 0', 'Итоговая стоимость (руб.)'],
    ['status_id', 'INT', 'FK -> rental_statuses(id)', 'Текущий статус аренды'],
    ['created_by', 'INT', 'FK -> users(id)', 'Пользователь, оформивший аренду'],
    ['created_at', 'TIMESTAMP', 'DEFAULT NOW()', 'Дата оформления'],
])

add_para(
    'Для обеспечения производительности запросов созданы следующие индексы: '
    'idx_rentals_client (по client_id), idx_rentals_equipment (по equipment_id), '
    'idx_rentals_status (по status_id), idx_rentals_dates (составной по start_date '
    'и end_date), idx_equipment_category (по category_id), idx_equipment_status '
    '(по status_id). Индексы ускоряют выполнение фильтрации, сортировки и JOIN-операций.'
)

add_para(
    'Взаимодействие приложения с базой данных осуществляется через Entity Framework '
    'Core 8 с провайдером Npgsql. Конфигурация модели выполнена через Fluent API '
    'в методе OnModelCreating класса AppDbContext: заданы ограничения уникальности, '
    'точность числовых полей (precision 10,2 и 12,2), поведение каскадного удаления '
    '(ClientSetNull), значения по умолчанию для полей created_at.'
)

# --- 2.2 ---
doc.add_heading('2.2 Администрирование базы данных', level=2)

add_para(
    'Администрирование базы данных ToolDrive включает задачи резервного копирования, '
    'управления ролями доступа, мониторинга производительности и управления подключениями.'
)

add_para('Резервное копирование.', bold=True)
add_para(
    'Для создания резервных копий базы данных используется утилита pg_dump, входящая '
    'в состав PostgreSQL. Рекомендуемая команда: pg_dump -U postgres -F c -b -v '
    '-f tooldrive_backup.dump tooldrive. Параметр -F c указывает формат custom, '
    'позволяющий выборочное восстановление отдельных таблиц. Восстановление '
    'выполняется командой pg_restore -U postgres -d tooldrive tooldrive_backup.dump. '
    'Рекомендуется настроить автоматическое ежедневное резервное копирование '
    'через планировщик задач Windows.'
)

add_para('Ролевая модель доступа.', bold=True)
add_para(
    'На уровне СУБД создан пользователь postgres с полными правами на базу tooldrive. '
    'Приложение подключается к БД с использованием единой строки подключения, '
    'хранящейся в файле appsettings.json. Разграничение доступа реализовано '
    'на прикладном уровне через ролевую модель RBAC (Role-Based Access Control): '
    'Admin — полный доступ, Manager — работа с данными без управления пользователями, '
    'Operator — только просмотр и создание аренд.'
)

add_para('Мониторинг.', bold=True)
add_para(
    'Для мониторинга состояния базы данных используются системные представления '
    'PostgreSQL: pg_stat_activity (активные соединения и выполняемые запросы), '
    'pg_stat_user_tables (статистика по таблицам: количество операций seq_scan, '
    'idx_scan, обновлений и удалений). Это позволяет выявлять медленные запросы, '
    'оценивать эффективность индексов и контролировать нагрузку на БД.'
)

add_para('Управление подключениями.', bold=True)
add_para(
    'Строка подключения вынесена в файл конфигурации appsettings.json и загружается '
    'при старте приложения через Microsoft.Extensions.Configuration. Формат: '
    'Host=localhost;Database=tooldrive;Username=postgres;Password=***. При создании '
    'каждого запроса к БД создаётся новый экземпляр AppDbContext через фабричный '
    'метод App.CreateDbContext(), что обеспечивает изоляцию операций и корректную '
    'работу в многопоточном окружении WPF.'
)

# --- 2.3 ---
print("[5/8] Chapter 2.3 - Modules + screenshots...")

doc.add_heading('2.3 Разработка программных модулей', level=2)

add_para(
    'Информационная система ToolDrive состоит из набора программных модулей, '
    'каждый из которых реализует определённый функциональный блок. Архитектура '
    'приложения построена на паттерне MVVM (Model-View-ViewModel), обеспечивающем '
    'разделение логики представления, бизнес-логики и данных.'
)

# Login
add_para('Модуль авторизации.', bold=True)
add_para(
    'Модуль авторизации реализован в классах LoginWindow (представление) и LoginViewModel '
    '(логика). При запуске приложения отображается окно входа с полями «Логин» '
    'и «Пароль». Для поля пароля используется элемент PasswordBox, не поддерживающий '
    'прямое связывание данных (WPF security best practice). Пароль передаётся '
    'в ViewModel через code-behind. Алгоритм авторизации: проверка заполненности '
    'полей, поиск пользователя по логину в БД, проверка флага is_active, верификация '
    'пароля через BCrypt.Net.BCrypt.Verify(). При успешном входе вызывается '
    'AppSession.Login(), обновляется поле last_login_at и открывается главное окно.',
    spacing_after=6
)
add_figure(os.path.join(SCRN, "login.png"), "Окно авторизации", width=Inches(3.5))

# Main Window
add_para('Модуль навигации (главное окно).', bold=True)
add_para(
    'Главное окно приложения (MainWindow) реализует навигацию между модулями '
    'через боковую панель (sidebar) шириной 260 пикселей. В верхней части сайдбара '
    'размещён логотип, в нижней — информация о текущем пользователе (ФИО, роль), '
    'кнопки «СМЕНИТЬ ПАРОЛЬ» и «ВЫЙТИ». Навигационные элементы: Техника, '
    'Клиенты, Аренда, Отчёты, Пользователи. Видимость пунктов меню зависит '
    'от роли: Оператор не видит «Отчёты» и «Пользователи», Менеджер не видит '
    '«Пользователи». Активный пункт выделен жёлтой полосой слева и акцентным цветом.',
    spacing_after=6
)
add_figure(os.path.join(SCRN, "equipment.png"), "Главное окно — страница «Техника»", width=Inches(5.5))

# Clients
add_para('Модуль управления клиентами.', bold=True)
add_para(
    'Модуль реализован в ClientsPage.xaml и ClientViewModel.cs. Предоставляет '
    'возможность просмотра, поиска, добавления, редактирования и удаления клиентов. '
    'Поддерживаются два типа клиентов: физические лица (с паспортными данными) '
    'и юридические лица (с названием компании). Поиск осуществляется по ФИО, '
    'телефону и названию компании (регистронезависимый). Диалоговое окно '
    'добавления/редактирования переключает видимость поля «Компания» в зависимости '
    'от выбранного типа клиента через RadioButton.',
    spacing_after=6
)
add_figure(os.path.join(SCRN, "clients.png"), "Страница «Клиенты»", width=Inches(5.5))

# Rentals
add_para('Модуль оформления аренды.', bold=True)
add_para(
    'Модуль аренды (RentalsPage, RentalViewModel) является центральным '
    'бизнес-модулем системы. Отображает список всех аренд с фильтрацией по '
    'статусу и диапазону дат. Кнопки: «НОВАЯ АРЕНДА» (доступна всем ролям), '
    '«ЗАВЕРШИТЬ» и «ОТМЕНИТЬ» (только Admin и Manager). При создании новой '
    'аренды через диалоговое окно пользователь выбирает клиента, доступную '
    'технику (статус = «Доступна»), даты начала и окончания. Система автоматически '
    'рассчитывает стоимость: daily_rate * количество дней. При сохранении аренды '
    'статус техники меняется на «В аренде» (StatusId = 2). При завершении '
    'или отмене аренды статус техники возвращается на «Доступна» (StatusId = 1).',
    spacing_after=6
)
add_figure(os.path.join(SCRN, "rentals.png"), "Страница «Аренда»", width=Inches(5.5))

# Reports
add_para('Модуль отчётов и аналитики.', bold=True)
add_para(
    'Модуль отчётов (ReportsPage, ReportsViewModel) предоставляет четыре '
    'вида аналитики, переключаемых через TabControl: 1) «Активные аренды» — '
    'таблица текущих аренд со статусом «Активна»; 2) «Выручка» — расчёт '
    'суммарной выручки за указанный период по завершённым арендам с визуализацией '
    'через столбчатую диаграмму OxyPlot; 3) «Загруженность» — таблица '
    'с количеством аренд, суммарным количеством дней и выручкой по каждой '
    'единице техники; 4) «Топ клиентов» — рейтинг клиентов по количеству '
    'аренд и сумме расходов. Доступ к отчётам ограничен ролями Admin и Manager.',
    spacing_after=6
)
add_figure(os.path.join(SCRN, "reports.png"), "Страница «Отчёты» — активные аренды", width=Inches(5.5))

# Users
add_para('Модуль управления пользователями.', bold=True)
add_para(
    'Модуль управления пользователями (UsersPage, UsersViewModel) доступен '
    'исключительно администратору. Позволяет: добавлять новых пользователей '
    'с назначением роли и паролем (хешируется через BCrypt с cost factor 11), '
    'редактировать данные существующих пользователей (логин, ФИО, роль, '
    'опционально пароль), блокировать и разблокировать аккаунты (флаг is_active), '
    'удалять пользователей. Система защищена от самоблокировки и самоудаления: '
    'администратор не может заблокировать или удалить собственную учётную запись. '
    'Удаление пользователя запрещено при наличии связанных аренд.',
    spacing_after=6
)
add_figure(os.path.join(SCRN, "users.png"), "Страница «Пользователи»", width=Inches(5.5))

add_para('Модуль смены пароля.', bold=True)
add_para(
    'Диалоговое окно смены пароля (ChangePasswordDialog) доступно всем '
    'пользователям через кнопку «СМЕНИТЬ ПАРОЛЬ» в боковой панели. '
    'Требует ввода текущего пароля (верифицируется через BCrypt.Verify()), '
    'нового пароля (минимум 6 символов) и подтверждения. При успешной смене '
    'обновляется поле password_hash в таблице users.'
)

# --- 2.4 ---
print("[6/8] Chapter 2.4 - Security...")

doc.add_heading('2.4 Информационная безопасность', level=2)

add_para(
    'Обеспечение информационной безопасности является критически важным аспектом '
    'разработки информационной системы ToolDrive. В системе реализован комплекс '
    'мер защиты на нескольких уровнях.'
)

add_para('Хеширование паролей.', bold=True)
add_para(
    'Все пароли пользователей хранятся в базе данных исключительно в виде '
    'BCrypt-хешей с cost factor 11 (2048 итераций ключевого расширения). '
    'Алгоритм BCrypt обеспечивает защиту от атак по словарю и радужным таблицам '
    'за счёт использования уникальной соли для каждого хеша и адаптивной '
    'вычислительной сложности. Хеширование выполняется при создании '
    'пользователя (BCrypt.HashPassword()) и при смене пароля. Верификация '
    'при авторизации — через BCrypt.Verify().'
)

add_para('Защита от SQL-инъекций.', bold=True)
add_para(
    'Все операции с базой данных выполняются через Entity Framework Core, '
    'который автоматически использует параметризованные запросы (prepared '
    'statements). Это полностью исключает возможность SQL-инъекций, '
    'так как пользовательские данные никогда не встраиваются непосредственно '
    'в текст SQL-запроса. Дополнительно используется метод FindAsync() '
    'для получения записей по первичному ключу и LINQ-запросы для фильтрации.'
)

add_para('Ролевая модель доступа (RBAC).', bold=True)
add_para(
    'Система реализует трёхуровневую ролевую модель. Разграничение доступа '
    'обеспечивается на двух уровнях: 1) уровень UI — видимость элементов '
    'управления контролируется через RoleVisibilityConverter, который проверяет '
    'текущую роль из AppSession; 2) уровень команд — свойства CanAddEdit '
    'и CanDelete в ViewModel определяют доступность операций через привязку '
    'к Visibility кнопок.'
)

add_para('Матрица прав доступа:', bold=True, spacing_after=6)

rbac_headers = ['Действие', 'Admin', 'Manager', 'Operator']
rbac_rows = [
    ['Просмотр техники/клиентов/аренды', 'Да', 'Да', 'Да'],
    ['Добавить/редактировать технику и клиентов', 'Да', 'Да', 'Нет'],
    ['Удалить технику/клиентов', 'Да', 'Нет', 'Нет'],
    ['Создать аренду', 'Да', 'Да', 'Да'],
    ['Завершить/отменить аренду', 'Да', 'Да', 'Нет'],
    ['Просмотр отчётов', 'Да', 'Да', 'Нет'],
    ['Управление пользователями', 'Да', 'Нет', 'Нет'],
    ['Сменить свой пароль', 'Да', 'Да', 'Да'],
]
add_table(rbac_headers, rbac_rows, col_widths=[6, 2.5, 2.5, 2.5])

add_para('Защита элементов интерфейса.', bold=True)
add_para(
    'Поле пароля реализовано через элемент PasswordBox, который '
    'по архитектуре WPF не поддерживает привязку данных (data binding). '
    'Это предотвращает утечку пароля через систему свойств WPF. '
    'Пароль передаётся в ViewModel через code-behind метод DoLogin(), '
    'что является рекомендованной практикой безопасности Microsoft.'
)

add_para('Глобальная обработка исключений.', bold=True)
add_para(
    'В файле App.xaml.cs реализован обработчик Application.DispatcherUnhandledException, '
    'перехватывающий все необработанные исключения на уровне UI-потока. Это предотвращает '
    'аварийное завершение приложения и отображает пользователю информативное сообщение '
    'об ошибке через MessageBox.'
)

add_para('Валидация данных.', bold=True)
add_para(
    'Валидация входных данных выполняется на нескольких уровнях: 1) клиентская '
    'валидация в диалоговых окнах (проверка обязательных полей, формата данных); '
    '2) серверная валидация в ViewModel (проверка бизнес-правил: запрет удаления '
    'техники с активными арендами, проверка уникальности логина при создании '
    'пользователя); 3) уровень базы данных (ограничения CHECK, NOT NULL, UNIQUE, '
    'FOREIGN KEY).'
)

# ================================================================
# [7/8] ЗАКЛЮЧЕНИЕ + ИСТОЧНИКИ
# ================================================================
print("[7/8] Conclusion + Sources...")

doc.add_heading('ЗАКЛЮЧЕНИЕ', level=1)

add_para(
    'В рамках курсовой работы была спроектирована и разработана информационная '
    'система ToolDrive для автоматизации процесса аренды строительной техники '
    'и профессионального оборудования. Все поставленные задачи были выполнены:'
)

conclusions = [
    'Построена модель бизнес-процессов предприятия по аренде строительной техники, выявлены ключевые точки автоматизации: учёт техники, ведение клиентской базы, оформление аренды, формирование отчётности. Изучены существующие аналоги (1С:Аренда, Renty), сформулированы функциональные и нефункциональные требования.',
    'Разработана схема базы данных из 7 таблиц в третьей нормальной форме с механизмом каскадного управления статусами: при создании аренды статус техники автоматически изменяется на «В аренде», при завершении — возвращается в «Доступна». Реализовано 6 индексов для оптимизации запросов.',
    'Создана модульная архитектура десктоп-приложения на основе паттерна MVVM с независимой навигацией по ролям: Администратор видит все 5 разделов, Менеджер — 4 раздела (без Пользователей), Оператор — 3 раздела (без Отчётов и Пользователей). Навигация реализована через RoleVisibilityConverter.',
    'Реализован автоматический расчёт стоимости аренды на основе суточной ставки и количества дней, а также система контроля сроков возврата техники с визуальной индикацией статусов (активна, завершена, просрочена).',
    'Обеспечена безопасность данных: криптографическое хеширование паролей BCrypt (cost factor 11), защита от SQL-инъекций через параметризованные запросы EF Core, разграничение прав на уровне интерфейса с помощью конвертеров видимости и RBAC-матрицы.',
]
for c in conclusions:
    doc.add_paragraph(c, style='List Number')

add_para(
    'Информационная система реализована с использованием современного стека '
    'технологий: C# / .NET 8, WPF, Entity Framework Core 8, PostgreSQL 16, '
    'BCrypt.Net, OxyPlot. Приложение имеет интуитивно понятный интерфейс '
    'с тёмной темой оформления и полностью готово к использованию.'
)

add_para(
    'В качестве направлений дальнейшего развития можно выделить: '
    'разработку мобильного приложения-клиента для оперативного доступа к данным, '
    'интеграцию с бухгалтерскими системами (1С) для автоматизации документооборота, '
    'внедрение GPS-мониторинга техники для отслеживания местоположения '
    'арендованного оборудования, а также добавление модуля уведомлений '
    'о предстоящем окончании сроков аренды.'
)

# SOURCES
doc.add_heading('СПИСОК ИСПОЛЬЗОВАННЫХ ИСТОЧНИКОВ', level=1)

sources = [
    'Рихтер, Дж. CLR via C#. Программирование на платформе Microsoft .NET Framework 4.5 на языке C# / Дж. Рихтер. — 4-е изд. — Санкт-Петербург: Питер, 2022. — 896 с.',
    'Троелсен, Э. Язык программирования C# 10 и платформа .NET 6 / Э. Троелсен, Ф. Джепикс. — 10-е изд. — Москва: Вильямс, 2023. — 1280 с.',
    'Фримен, А. Entity Framework Core в действии / А. Фримен. — Санкт-Петербург: Питер, 2022. — 624 с.',
    'Момжян, Б. PostgreSQL. Основы, практика, администрирование / Б. Момжян. — Санкт-Петербург: БХВ-Петербург, 2021. — 384 с.',
    'Фаулер, М. Архитектура корпоративных программных приложений / М. Фаулер. — 2-е изд. — Москва: Вильямс, 2020. — 544 с.',
    'Microsoft. .NET 8 Documentation [Электронный ресурс]. — Режим доступа: https://learn.microsoft.com/dotnet/ (дата обращения: 15.02.2026).',
    'Microsoft. Windows Presentation Foundation (WPF) [Электронный ресурс]. — Режим доступа: https://learn.microsoft.com/dotnet/desktop/wpf/ (дата обращения: 15.02.2026).',
    'Microsoft. Entity Framework Core Documentation [Электронный ресурс]. — Режим доступа: https://learn.microsoft.com/ef/core/ (дата обращения: 15.02.2026).',
    'PostgreSQL Global Development Group. PostgreSQL 16 Documentation [Электронный ресурс]. — Режим доступа: https://www.postgresql.org/docs/16/ (дата обращения: 15.02.2026).',
    'BCrypt.Net-Next. GitHub Repository [Электронный ресурс]. — Режим доступа: https://github.com/BcryptNet/bcrypt.net (дата обращения: 15.02.2026).',
    'OxyPlot. Plotting library for .NET [Электронный ресурс]. — Режим доступа: https://oxyplot.github.io/ (дата обращения: 15.02.2026).',
    'ГОСТ 34.602-2020. Информационные технологии. Комплекс стандартов на автоматизированные системы. Техническое задание на создание автоматизированной системы. — Москва: Стандартинформ, 2020.',
    'ГОСТ 19.201-78. Единая система программной документации. Техническое задание. Требования к содержанию и оформлению. — Москва: Стандартинформ, 2010.',
    'Гамма, Э. Приёмы объектно-ориентированного проектирования. Паттерны проектирования / Э. Гамма, Р. Хелм, Р. Джонсон, Дж. Влиссидес. — Санкт-Петербург: Питер, 2021. — 368 с.',
    'Макконнелл, С. Совершенный код. Мастер-класс / С. Макконнелл. — 2-е изд. — Москва: Русская редакция, 2020. — 896 с.',
]
for src in sources:
    p = doc.add_paragraph(src, style='List Number')
    p.paragraph_format.first_line_indent = Cm(0)

# ================================================================
# [8/8] ПРИЛОЖЕНИЯ
# ================================================================
print("[8/8] Appendices...")

# ПРИЛОЖЕНИЕ А
doc.add_heading('ПРИЛОЖЕНИЕ А', level=1)
add_para('Учётные записи пользователей системы ToolDrive', bold=True,
         alignment=WD_ALIGN_PARAGRAPH.CENTER, indent=False, spacing_after=12)

add_table(
    ['Роль', 'Логин', 'Пароль', 'ФИО'],
    [
        ['Admin', 'admin', '123123', 'Иванов Алексей Петрович'],
        ['Manager', 'manager1', '123123', 'Смирнова Елена Владимировна'],
        ['Manager', 'manager2', '123123', 'Козлов Дмитрий Сергеевич'],
        ['Operator', 'operator1', '123123', 'Новикова Анна Михайловна'],
    ],
    col_widths=[3, 3, 3, 7]
)

# ПРИЛОЖЕНИЕ Б
doc.add_heading('ПРИЛОЖЕНИЕ Б', level=1)
add_para('Листинг ключевых фрагментов кода', bold=True,
         alignment=WD_ALIGN_PARAGRAPH.CENTER, indent=False, spacing_after=12)

# Code fragment 1: LoginViewModel
add_para('Фрагмент 1 — Метод авторизации (LoginViewModel.cs)', bold=True, spacing_after=6)
code1 = """private async Task ExecuteLoginAsync()
{
    if (string.IsNullOrWhiteSpace(Login) || string.IsNullOrWhiteSpace(Password))
    {
        ErrorMessage = "Заполните все поля";
        return;
    }
    IsLoading = true;
    try
    {
        using var db = App.CreateDbContext();
        var user = await db.Users
            .Include(u => u.Role)
            .FirstOrDefaultAsync(u => u.Login == Login);

        if (user == null)
        { ErrorMessage = "Неверный логин или пароль"; return; }

        if (!user.IsActive)
        { ErrorMessage = "Аккаунт заблокирован"; return; }

        if (!BCrypt.Net.BCrypt.Verify(Password, user.PasswordHash))
        { ErrorMessage = "Неверный пароль"; return; }

        user.LastLoginAt = DateTime.UtcNow;
        await db.SaveChangesAsync();
        AppSession.Login(user, user.Role.Name);
        OnLoginSuccess?.Invoke();
    }
    catch (Exception ex)
    { ErrorMessage = $"Ошибка: {ex.Message}"; }
    finally { IsLoading = false; }
}"""

p = doc.add_paragraph()
p.paragraph_format.first_line_indent = Cm(0)
p.paragraph_format.space_after = Pt(6)
run = p.add_run(code1)
run.font.name = 'Consolas'
run.font.size = Pt(9)

# Code fragment 2: Rental creation
add_para('Фрагмент 2 — Создание аренды (RentalViewModel.cs)', bold=True, spacing_after=6)
code2 = """private async void CreateRental()
{
    var dialog = new RentalDialog();
    if (dialog.ShowDialog() == true && dialog.ResultRental != null)
    {
        var rental = dialog.ResultRental;
        rental.CreatedBy = AppSession.CurrentUser?.Id;
        using var db = App.CreateDbContext();
        db.Rentals.Add(rental);
        var equipment = await db.Equipment.FindAsync(rental.EquipmentId);
        if (equipment != null) equipment.StatusId = 2; // В аренде
        await db.SaveChangesAsync();
        await LoadData();
    }
}"""

p = doc.add_paragraph()
p.paragraph_format.first_line_indent = Cm(0)
p.paragraph_format.space_after = Pt(6)
run = p.add_run(code2)
run.font.name = 'Consolas'
run.font.size = Pt(9)

# Code fragment 3: AppDbContext
add_para('Фрагмент 3 — Конфигурация контекста (AppDbContext.cs, фрагмент)', bold=True, spacing_after=6)
code3 = """protected override void OnModelCreating(ModelBuilder modelBuilder)
{
    modelBuilder.Entity<User>(entity =>
    {
        entity.HasIndex(e => e.Login).IsUnique();
        entity.Property(e => e.Login).HasMaxLength(100);
        entity.Property(e => e.PasswordHash).HasMaxLength(255);
        entity.Property(e => e.FullName).HasMaxLength(200);
        entity.Property(e => e.CreatedAt).HasDefaultValueSql("now()");
        entity.HasOne(d => d.Role)
              .WithMany(p => p.Users)
              .HasForeignKey(d => d.RoleId)
              .OnDelete(DeleteBehavior.ClientSetNull);
    });
    modelBuilder.Entity<Equipment>(entity =>
    {
        entity.Property(e => e.DailyRate).HasPrecision(10, 2);
        entity.HasIndex(e => e.CategoryId);
        entity.HasIndex(e => e.StatusId);
    });
    modelBuilder.Entity<Rental>(entity =>
    {
        entity.Property(e => e.TotalCost).HasPrecision(12, 2);
        entity.HasIndex(e => new { e.StartDate, e.EndDate });
    });
}"""

p = doc.add_paragraph()
p.paragraph_format.first_line_indent = Cm(0)
run = p.add_run(code3)
run.font.name = 'Consolas'
run.font.size = Pt(9)

# ПРИЛОЖЕНИЕ В — Аннотация (ОТДЕЛЬНАЯ СЕКЦИЯ с полями 2 см)
new_section = doc.add_section()
new_section.top_margin = Cm(2)
new_section.bottom_margin = Cm(2)
new_section.left_margin = Cm(2)
new_section.right_margin = Cm(2)

doc.add_heading('ПРИЛОЖЕНИЕ В', level=1)
add_para('Аннотация', bold=True, alignment=WD_ALIGN_PARAGRAPH.CENTER, indent=False, spacing_after=12)

add_para(
    f'ПРОЕКТИРОВАНИЕ ИНФОРМАЦИОННОЙ СИСТЕМЫ ДЛЯ АВТОМАТИЗАЦИИ АРЕНДЫ '
    f'СТРОИТЕЛЬНОЙ ТЕХНИКИ И ПРОФЕССИОНАЛЬНОГО ОБОРУДОВАНИЯ',
    bold=True, alignment=WD_ALIGN_PARAGRAPH.CENTER, indent=False, spacing_after=6
)

add_para(f'{STUDENT}, студент 3-го курса', alignment=WD_ALIGN_PARAGRAPH.CENTER, indent=False)
add_para(f'Научный руководитель: {SUPERVISOR}', alignment=WD_ALIGN_PARAGRAPH.CENTER, indent=False)
add_para(
    'Старооскольский технологический институт им. А.А. Угарова (филиал) '
    'ФГАОУ ВО «НИТУ «МИСИС», Оскольский политехнический колледж',
    alignment=WD_ALIGN_PARAGRAPH.CENTER, indent=False, spacing_after=12
)

add_para(
    'В данной статье рассматривается процесс проектирования и разработки '
    'информационной системы ToolDrive, предназначенной для автоматизации '
    'учёта и управления арендой строительной техники. Система разработана '
    'на платформе .NET 8 с использованием WPF, Entity Framework Core 8 '
    'и СУБД PostgreSQL 16. Архитектура приложения построена на паттерне MVVM.'
)

add_para(
    'Актуальность работы обусловлена ростом рынка аренды строительной техники '
    'и необходимостью замены ручного учёта автоматизированными средствами. '
    'Существующие решения (1С:Аренда, Renty) либо имеют высокую стоимость, '
    'либо не обеспечивают необходимого уровня гибкости и безопасности.'
)

add_para(
    'Информационная система включает следующие функциональные модули: '
    'авторизация с BCrypt-хешированием паролей, каталог техники с фильтрацией '
    'по категории и статусу, управление клиентской базой (физические и юридические '
    'лица), оформление аренды с автоматическим расчётом стоимости, аналитические '
    'отчёты с визуализацией (OxyPlot), управление учётными записями пользователей. '
    'Реализована трёхуровневая ролевая модель доступа (Admin, Manager, Operator).'
)

add_para(
    'База данных содержит 7 таблиц в третьей нормальной форме, 6 индексов '
    'для оптимизации производительности и комплекс ограничений целостности. '
    'На этапе проектирования построены 5 UML-диаграмм: вариантов использования, '
    'последовательности, деятельности, сущность-связь и классов.'
)

add_para(
    'Меры информационной безопасности включают: хеширование паролей '
    'алгоритмом BCrypt (cost factor 11), защиту от SQL-инъекций через '
    'параметризованные запросы EF Core, использование PasswordBox без '
    'привязки данных, многоуровневую валидацию входных данных и глобальную '
    'обработку исключений.'
)

add_para(
    'Результатом работы является полностью функциональное десктоп-приложение '
    'с интуитивным интерфейсом в тёмной теме, готовое к внедрению в организации, '
    'занимающейся арендой строительной техники.'
)

add_para(
    'Ключевые слова: информационная система, аренда строительной техники, '
    'WPF, MVVM, Entity Framework Core, PostgreSQL, BCrypt, RBAC.',
    italic=True, spacing_after=12
)

# ================================================================
# НУМЕРАЦИЯ СТРАНИЦ
# ================================================================
add_page_numbers()

# ================================================================
# СОХРАНЕНИЕ
# ================================================================
doc.save(OUT)
print(f"\nPhase 1 complete. Saved to: {OUT}")
print(f"Figures: {fig_counter[0]}")
