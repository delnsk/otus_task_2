# Промпт 16

## Параметры

| Параметр | Значение |
| ----- | ----- |
| **Agent** | Cursor IDE |
| **Plugins, rules, skills, MCPs** | skill: docx; rule: log-agent-prompts.mdc |
| **Context** | docs/result_template.docx, docs/angular-editor_review.md |
| **Mode** | agent |
| **Model** | auto |

## Текст промпта

```
/docx создай документ на основе @docs/result_template.docx и заполни его данными из отчета @docs/angular-editor_review.md
```

## Результат

```
Создан scripts/build_result_docx.py; сгенерирован docs/angular-editor_result.docx по шаблону result_template.docx
с данными из angular-editor_review.md (студент: Максимов Андрей, репозиторий kolkov/angular-editor, разделы 1–5,
таблицы проблем, примеры кода, приложение с промптами 01–13). Пересборка: python scripts/build_result_docx.py
```
