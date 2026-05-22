# otus_task_2

Репозиторий для домашнего задания OTUS: **ревью opensource-проекта с помощью AI**.  
**Разобранный проект:** [@kolkov/angular-editor](https://github.com/kolkov/angular-editor) (локальная копия — каталог `angular-editor/`)

## Что сделано

- Собран контекст по репозиторию (Memory Bank, структура, точка входа).
- Проведён code review библиотеки `projects/angular-editor/`: баги, XSS/санитизация, архитектура, тесты и CI.
- Описан поток `sanitize` и вставки HTML.
- Итог оформлен по шаблону задания в Word; подробный отчёт — в Markdown.
- Все запросы к агенту зафиксированы в журнале промптов.

## Задание


|                          |                                                        |
| ------------------------ | ------------------------------------------------------ |
| Условия ДЗ               | [docs/source_task.md](docs/source_task.md)             |
| Шаблон отчёта (Markdown) | [docs/result_template.md](docs/result_template.md)     |
| Шаблон отчёта (Word)     | [docs/result_template.docx](docs/result_template.docx) |


## Результаты


| Формат       | Файл                                                               | Назначение                                          |
| ------------ | ------------------------------------------------------------------ | --------------------------------------------------- |
| **Markdown** | [docs/angular-editor_review.md](docs/angular-editor_review.md)     | Полное ревью с таблицами, примерами кода и выводами |
| **Word**     | [docs/angular-editor_result.docx](docs/angular-editor_result.docx) | Итог для сдачи (заполненный шаблон)                 |


Дополнительно:

- [docs/angular-editor_MEMORY_BANK.md](docs/angular-editor_MEMORY_BANK.md) — обзор репозитория для анализа
- [docs/angular-editor_sanitize_flow.md](docs/angular-editor_sanitize_flow.md) — карта потока санитизации

Пересборка `.docx` после правок: `python scripts/build_result_docx.py`

## Промпты

Журнал запросов к Cursor: [docs/prompts/](docs/prompts/) (`prompt_01.md` … `prompt_16.md`).