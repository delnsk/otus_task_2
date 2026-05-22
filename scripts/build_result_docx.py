#!/usr/bin/env python3
"""Build docs/angular-editor_result.docx from template + review markdown."""

from __future__ import annotations

import re
from pathlib import Path

from docx import Document
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Pt

ROOT = Path(__file__).resolve().parents[1]
TEMPLATE = ROOT / "docs" / "result_template.docx"
REVIEW_MD = ROOT / "docs" / "angular-editor_review.md"
OUTPUT = ROOT / "docs" / "angular-editor_result.docx"

STUDENT_NAME = "Максимов Андрей"
REPO_URL = "https://github.com/kolkov/angular-editor"
DOC_TITLE = "Ревью библиотеки @kolkov/angular-editor"


def add_hyperlink(paragraph, url: str, text: str) -> None:
    part = paragraph.part
    r_id = part.relate_to(
        url,
        "http://schemas.openxmlformats.org/officeDocument/2006/relationships/hyperlink",
        is_external=True,
    )
    hyperlink = OxmlElement("w:hyperlink")
    hyperlink.set(qn("r:id"), r_id)
    run = OxmlElement("w:r")
    r_pr = OxmlElement("w:rPr")
    color = OxmlElement("w:color")
    color.set(qn("w:val"), "1155CC")
    r_pr.append(color)
    underline = OxmlElement("w:u")
    underline.set(qn("w:val"), "single")
    r_pr.append(underline)
    run.append(r_pr)
    text_elem = OxmlElement("w:t")
    text_elem.text = text
    run.append(text_elem)
    hyperlink.append(run)
    paragraph._p.append(hyperlink)


def clear_body_keep_styles(doc: Document) -> None:
    body = doc.element.body
    for child in list(body):
        if child.tag.endswith("}sectPr"):
            continue
        body.remove(child)


def add_para(doc: Document, text: str, style: str | None = None) -> None:
    p = doc.add_paragraph(style=style)
    if text:
        p.add_run(text)


def add_code_block(doc: Document, lines: list[str]) -> None:
    for line in lines:
        p = doc.add_paragraph()
        run = p.add_run(line)
        run.font.name = "Consolas"
        run.font.size = Pt(10)


def add_table(doc: Document, headers: list[str], rows: list[list[str]]) -> None:
    table = doc.add_table(rows=1 + len(rows), cols=len(headers))
    hdr_cells = table.rows[0].cells
    for i, h in enumerate(headers):
        hdr_cells[i].text = h
    for r_idx, row in enumerate(rows):
        cells = table.rows[r_idx + 1].cells
        for c_idx, val in enumerate(row):
            cells[c_idx].text = val


def build_document() -> Document:
    doc = Document(str(TEMPLATE))
    clear_body_keep_styles(doc)

    header = doc.add_paragraph()
    header.add_run(f"Студент: {STUDENT_NAME}")
    header.add_run().add_break()
    header.add_run("Ссылка на репозиторий: ")
    add_hyperlink(header, REPO_URL, REPO_URL)

    doc.add_paragraph(DOC_TITLE, style="Heading3")

    # --- Section 1 ---
    doc.add_paragraph(
        "1. Краткое описание проекта и выбранной области анализа", style="Heading4"
    )
    add_para(
        doc,
        "Проект: AngularEditor — open-source Rich Text / WYSIWYG-компонент для Angular 20+. "
        "Реализован на contenteditable и document.execCommand, с панелью инструментов, "
        "загрузкой изображений и режимом просмотра HTML-исходника.",
    )
    add_para(doc, "Структура (scope review):")
    add_table(
        doc,
        ["Путь", "Назначение"],
        [
            ["projects/angular-editor/src/lib/editor/", "Главный компонент, CVA, sanitize, paste"],
            ["projects/angular-editor/src/lib/ae-toolbar/", "Toolbar, upload, ссылки, видео"],
            ["projects/angular-editor/src/lib/angular-editor.service.ts", "Команды редактора, selection, HTTP upload"],
            ["projects/angular-editor/src/lib/config.ts", "AngularEditorConfig, defaults"],
            ["projects/angular-editor/src/public-api.ts", "Публичные экспорты"],
            ["projects/angular-editor/src/lib/*.spec.ts", "Unit-тесты"],
            [".github/workflows/npm-publish.yml", "CI при релизе"],
        ],
    )
    add_para(doc, "Цепочка инициализации (точки входа):")
    for item in [
        "public-api.ts → экспорт AngularEditorModule, AngularEditorComponent.",
        "Потребитель: imports: [AngularEditorModule, HttpClientModule] (README).",
        "Шаблон: <angular-editor formControlName=\"html\" [config]=\"cfg\">.",
        "AngularEditorComponent (selector: angular-editor) — providers: [NG_VALUE_ACCESSOR, AngularEditorService].",
        "ngAfterViewInit → опционально focus(); первый ввод → configure() → настройка upload/separator в сервисе.",
    ]:
        add_para(doc, item)

    # --- Section 2 ---
    doc.add_paragraph("2. Найденные проблемы", style="Heading4")

    doc.add_paragraph("2.1. Логические ошибки и потенциальные баги", style="Heading5")
    add_table(
        doc,
        ["Файл:строка", "Проблема", "Почему это баг", "Серьёзность"],
        [
            ["angular-editor.component.ts:426-433", "getCustomTags() без проверки customClasses", "TypeError при executeCommand('default')", "Высокая"],
            ["angular-editor.component.ts:187-192", "onTextAreaBlur: parent.classList без проверки parent", "relatedTarget.parentElement может быть null", "Средняя"],
            ["angular-editor.component.ts:388-394", "exec(): userSelection.focusNode без проверки", "getSelection() может вернуть null", "Средняя"],
            ["ae-toolbar.component.html:10+", "ID кнопок 'bold-' + id при пустом id", "Дубли DOM id при нескольких редакторах", "Средняя"],
            ["angular-editor.service.ts:107-111", "saveSelection: недостижимая ветка else if", "Мёртвый код", "Низкая"],
            ["angular-editor.service.ts:126-128", "restoreSelection возвращает true без восстановления", "Selection может не восстановиться", "Низкая"],
            ["angular-editor.component.ts:226-228", "togglePlaceholder с инвертированным флагом", "Рассинхронизация placeholder", "Низкая"],
        ],
    )
    add_para(doc, "Пример (customClasses):")
    add_code_block(
        doc,
        [
            "getCustomTags() {",
            "  const tags = ['span'];",
            "  this.config.customClasses.forEach(x => { ... });",
            "  return tags.join(',');",
            "}",
        ],
    )

    doc.add_paragraph("2.2. Уязвимости безопасности", style="Heading5")
    add_table(
        doc,
        ["Файл:строка", "Сценарий", "Рекомендация"],
        [
            ["config.ts:90, component.ts:279-282", "sanitize: false — сырой HTML в DOM и модели", "Не отключать для пользовательского ввода; документировать XSS"],
            ["angular-editor.service.ts:88-90", "insertHtml без санитизации до execCommand", "Санитизировать строку до вставки"],
            ["angular-editor.service.ts:42-48", "createLink: конкатенация url в HTML", "Экранировать URL; запретить javascript:"],
            ["angular-editor.service.ts:397-414", "YouTube embed: videoUrl в href/src без encoding", "Белый список хостов, encodeURI, CSP"],
            ["angular-editor.component.ts:114-119", "rawPaste + insertHTML", "insertText или sanitize перед вставкой"],
            ["ae-toolbar.component.ts:327-343", "Upload: только image/*, нет лимита размера", "Лимит байт, magic bytes, запрет SVG с script"],
            ["README", "HttpClientModule обязателен, не в peerDependencies", "Добавить @angular/common/http в peer"],
        ],
    )
    add_para(doc, "Пример (createLink): XSS через insertHTML при вводе URL в prompt.")

    doc.add_paragraph("2.3. Архитектура и связность", style="Heading5")
    for item in [
        "Смешение ответственности в AngularEditorService (~500 строк): форматирование, HTTP, video oEmbed, DOM Range.",
        "Зависимость от document.execCommand (deprecated).",
        "HttpClient вне модуля — контракт только через README.",
        "Не standalone — усложняет adoption при Angular 20+.",
        "Мёртвый код: filterStyles(), checkSelection() не вызываются.",
        "Плюсы: customButtons, toolbarHiddenButtons, CustomClass (inline/block/auto).",
    ]:
        add_para(doc, item)

    doc.add_paragraph("2.4. Читаемость и best practices", style="Heading5")
    add_table(
        doc,
        ["Файл:строка", "Замечание"],
        [
            ["angular-editor.component.ts:58-59, 239, 258", "Широкое использование any для CVA и listeners"],
            ["angular-editor.service.ts:138", "executeInNextQueueIteration — magic delay 1e2 ms"],
            ["ae-toolbar.component.ts:269, 280", "prompt() для URL — блокирующий UX"],
            ["angular-editor.component.ts:348", "TODO: move to service"],
            ["README API table", "Опечатки bolean в документации"],
        ],
    )
    add_para(doc, "Повсеместный document.execCommand — MDN deprecated; нужен план миграции.")

    doc.add_paragraph("2.5. Тесты, документация, инфраструктура", style="Heading5")
    add_table(
        doc,
        ["Область", "Состояние", "Пробел"],
        [
            ["Unit-тесты компонента", "2 теста (should create, rawPaste)", "Нет sanitize, blur, toggle mode, writeValue"],
            ["Unit-тесты сервиса", "Покрытие createCustomClass", "Нет createLink, insertHtml, upload"],
            ["CI", "Тесты при publish tag", "Нет lint/test на PR"],
            ["README", "Подробный getting started", "Риски sanitize: false, HttpClient не как peer"],
            ["ESLint", ".eslintrc.json в lib", "Не проверялся запуск в сессии"],
        ],
    )

    doc.add_paragraph("2.6. Дополнительные наблюдения", style="Heading5")
    add_para(
        doc,
        "TODO по toggleEditorMode; CI в основном при теге. Критичный разрыв: санитизация на выходе CVA, "
        "но не на всех путях вставки в DOM (см. docs/angular-editor_sanitize_flow.md).",
    )

    # --- Section 3 ---
    doc.add_paragraph(
        "3. Конкретные примеры кода (поток sanitize и вставка HTML)", style="Heading4"
    )
    add_para(doc, "Полная карта: docs/angular-editor_sanitize_flow.md")

    doc.add_paragraph("3.1. Значение по умолчанию", style="Heading5")
    add_code_block(doc, ["// config.ts:88-90", "sanitize: true,"])

    doc.add_paragraph("3.2. Санитизация при выводе в форму", style="Heading5")
    add_code_block(
        doc,
        [
            "// angular-editor.component.ts:223-225",
            "this.onChange(this.config.sanitize ?",
            "  this.sanitizer.sanitize(SecurityContext.HTML, html) : html);",
        ],
    )

    doc.add_paragraph("3.3. Вставка без предварительной очистки", style="Heading5")
    add_code_block(
        doc,
        [
            "// angular-editor.service.ts:88-90",
            "this.doc.execCommand('insertHTML', false, html);",
        ],
    )

    doc.add_paragraph("3.4. Заключение", style="Heading5")
    add_para(
        doc,
        "Опция sanitize защищает значение модели и writeValue, но не все каналы мутации contenteditable. "
        "Для HTML на сервере и [innerHTML] нужна серверная или повторная санитизация при рендере.",
    )

    # --- Section 4 ---
    doc.add_paragraph("4. Предложения улучшений", style="Heading4")

    doc.add_paragraph("Срочные (высокий риск)", style="Heading5")
    for item in [
        "Исправить getCustomTags: customClasses?.forEach или ?? [] (component.ts:426).",
        "Санитизировать перед insertHtml/createLink/video embed (service.ts:42-48, 88-90, 397-414).",
        "Документировать XSS-риск sanitize: false в README и JSDoc.",
        "Обязать уникальный [id] при нескольких редакторах или генерировать id автоматически.",
    ]:
        add_para(doc, item)

    doc.add_paragraph("Среднесрочные", style="Heading5")
    for item in [
        "Unit-тесты: sanitize true/false, writeValue с опасным HTML, createLink с malicious URL.",
        "Guard в onTextAreaBlur и exec() на null parent/selection.",
        "HttpClient в peerDependencies или importProvidersFrom в документации v20+.",
        "CI workflow на pull_request (lint + test:lib).",
    ]:
        add_para(doc, item)

    doc.add_paragraph("Долгосрочные", style="Heading5")
    for item in [
        "План миграции с execCommand на Selection API / современный editing toolkit.",
        "Разделить AngularEditorService на CommandService, UploadService, EmbedService.",
        "Standalone-компоненты с provideAngularEditor().",
        "Удалить мёртвый код (filterStyles, checkSelection, дубли saveSelection).",
    ]:
        add_para(doc, item)

    # --- Section 5 ---
    doc.add_paragraph("5. Итоговый вывод", style="Heading4")
    add_para(
        doc,
        "Оценка: библиотека практична и поддерживается (Angular 20+, CI на релизе, CustomClass), "
        "но для неподготовленного к XSS HTML-редактора остаются пробелы: execCommand, опциональное "
        "отключение sanitize, слабое тестирование безопасности.",
    )
    add_para(doc, "Главные риски: XSS через toolbar/HTML mode; insertHtml без санитизации; краши при неполном config/blur.")
    add_para(doc, "Топ-3 приоритета для maintainers:")
    for item in [
        "Закрыть XSS-векторы на всех путях вставки HTML (не только CVA onChange).",
        "Исправить краши (customClasses, null-safe blur/selection).",
        "Расширить тесты и CI на sanitize/upload и PR-проверки.",
    ]:
        add_para(doc, item)

    # --- Appendix ---
    doc.add_paragraph("Приложение: использованные промпты", style="Heading4")
    add_para(
        doc,
        "Анализ выполнен в Cursor IDE (режим agent, модель auto). Контекст: "
        "docs/angular-editor_MEMORY_BANK.md, projects/angular-editor/. "
        "Дословные тексты — в docs/prompts/.",
    )

    prompts = _load_prompts_from_review()
    for num, text in prompts:
        doc.add_paragraph(f"Промпт {num:02d}", style="Heading5")
        add_code_block(doc, text.strip().splitlines())

    return doc


def _load_prompts_from_review() -> list[tuple[int, str]]:
    text = REVIEW_MD.read_text(encoding="utf-8")
    section = text.split("## 6. Приложение")[1] if "## 6. Приложение" in text else ""
    results: list[tuple[int, str]] = []
    for m in re.finditer(r"### Промпт (\d+).*?```\n(.*?)```", section, re.DOTALL):
        results.append((int(m.group(1)), m.group(2).strip()))
    if not results:
        prompts_dir = ROOT / "docs" / "prompts"
        for path in sorted(prompts_dir.glob("prompt_*.md")):
            num = int(path.stem.split("_")[1])
            body = path.read_text(encoding="utf-8")
            m = re.search(r"## Текст промпта\s+```\n(.*?)```", body, re.DOTALL)
            if m:
                results.append((num, m.group(1).strip()))
    return sorted(results, key=lambda x: x[0])


def main() -> None:
    if not TEMPLATE.exists():
        raise SystemExit(f"Template not found: {TEMPLATE}")
    doc = build_document()
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    doc.save(str(OUTPUT))
    print(f"Written: {OUTPUT}")


if __name__ == "__main__":
    main()
