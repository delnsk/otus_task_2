# Промпт 01

## Параметры


| Параметр                         | Значение                       |
| -------------------------------- | ------------------------------ |
| **Agent**                        | Cursor IDE                     |
| **Plugins, rules, skills, MCPs** | rule: log-agent-prompts        |
| **Context**                      | angular-editor/ (клон), README |
| **Mode**                         | agent                          |
| **Model**                        | auto                           |


## Текст промпта

```
Скачай репозиторий https://github.com/kolkov/angular-editor
Помоги быстро разобраться: сделай memory bank в docs/angular-editor_MEMORY_BANK.md
(что за проект, папки, главные классы, как подключается, на что смотреть по безопасности и тестам)
```

## Результат

```
Файл docs/angular-editor_MEMORY_BANK.md: обзор, структура lib/demo, CVA+сервис,
потоки данных, риски sanitize/upload, покрытие тестами и CI.
```

