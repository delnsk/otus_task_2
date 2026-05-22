# Code Review: @kolkov/angular-editor

**Ссылка на репозиторий:** [https://github.com/kolkov/angular-editor](https://github.com/kolkov/angular-editor)  
**Версия анализа:** main (lib v3.0.5)  
**Область анализа:** `projects/angular-editor/` — WYSIWYG-библиотека, публичный API, безопасность, тесты, CI

---

## 1. Краткое описание проекта и выбранной области анализа

**Проект:** AngularEditor — open-source Rich Text / WYSIWYG-компонент для Angular 20+. Реализован на `contenteditable` и устаревшем API `document.execCommand`, с панелью инструментов, загрузкой изображений и режимом просмотра HTML-исходника.

**Структура (scope review):**


| Путь                                                        | Назначение                                |
| ----------------------------------------------------------- | ----------------------------------------- |
| `projects/angular-editor/src/lib/editor/`                   | Главный компонент, CVA, sanitize, paste   |
| `projects/angular-editor/src/lib/ae-toolbar/`               | Toolbar, upload, ссылки, видео            |
| `projects/angular-editor/src/lib/angular-editor.service.ts` | Команды редактора, selection, HTTP upload |
| `projects/angular-editor/src/lib/config.ts`                 | `AngularEditorConfig`, defaults           |
| `projects/angular-editor/src/public-api.ts`                 | Публичные экспорты                        |
| `projects/angular-editor/src/lib/*.spec.ts`                 | Unit-тесты                                |
| `.github/workflows/npm-publish.yml`                         | CI при релизе                             |


**Цепочка инициализации (точки входа):**

1. `public-api.ts` → экспорт `AngularEditorModule`, `AngularEditorComponent`.
2. Потребитель: `imports: [AngularEditorModule, HttpClientModule]` (README).
3. Шаблон: `<angular-editor formControlName="html" [config]="cfg">`.
4. `AngularEditorComponent` (`selector: 'angular-editor'`) — `providers: [NG_VALUE_ACCESSOR, AngularEditorService]`.
5. `ngAfterViewInit` → опционально `focus()`; первый ввод → `configure()` → настройка upload/separator в сервисе.

---

## 2. Найденные проблемы

### 2.1. Логические ошибки и потенциальные баги


| Файл:строка                           | Проблема                                                                    | Почему это баг                                                                         | Серьёзность |
| ------------------------------------- | --------------------------------------------------------------------------- | -------------------------------------------------------------------------------------- | ----------- |
| `angular-editor.component.ts:426-433` | `getCustomTags()` вызывает `this.config.customClasses.forEach` без проверки | Если `customClasses` не задан, будет `TypeError` при `executeCommand('default')`       | Высокая     |
| `angular-editor.component.ts:187-192` | `onTextAreaBlur`: доступ к `parent.classList` без проверки `parent`         | `relatedTarget.parentElement` может быть `null` → падение при blur                     | Средняя     |
| `angular-editor.component.ts:388-394` | `exec()`: `userSelection.focusNode` без проверки `userSelection`            | Если `getSelection()` вернёт `null`, исключение при клике/keyup                        | Средняя     |
| `ae-toolbar.component.html:10+`       | ID кнопок `'bold-' + id` при пустом `id`                                    | Несколько редакторов без уникального `[id]` → дубли DOM id, неверная подсветка toolbar | Средняя     |
| `angular-editor.service.ts:107-111`   | `saveSelection`: ветка `else if (this.doc.getSelection && ...)` недостижима | Дублирует условие; мёртвый код, путаница при сопровождении                             | Низкая      |
| `angular-editor.service.ts:126-128`   | `restoreSelection` в else возвращает `true` без восстановления              | Selection может не восстановиться в старых браузерах                                   | Низкая      |
| `angular-editor.component.ts:226-228` | `togglePlaceholder` вызывается с инвертированным флагом                     | Логика placeholder может рассинхронизироваться с пустым контентом                      | Низкая      |


**Пример (customClasses):**

```424:433:angular-editor/projects/angular-editor/src/lib/editor/angular-editor.component.ts
  getCustomTags() {
    const tags = ['span'];
    this.config.customClasses.forEach(x => {
      if (x.tag !== undefined) {
        if (!tags.includes(x.tag)) {
          tags.push(x.tag);
        }
      }
    });
    return tags.join(',');
  }
```

---

### 2.2. Уязвимости безопасности


| Файл:строка                            | Сценарий                                                         | Рекомендация                                                               |
| -------------------------------------- | ---------------------------------------------------------------- | -------------------------------------------------------------------------- |
| `config.ts:90`, `component.ts:279-282` | `sanitize: false` — сырой HTML в DOM и модели                    | Никогда не отключать для пользовательского ввода; документировать риск XSS |
| `angular-editor.service.ts:88-90`      | `insertHtml` без санитизации до `execCommand`                    | Санитизировать строку до вставки или использовать безопасный парсер        |
| `angular-editor.service.ts:42-48`      | `createLink`: конкатенация `url` в HTML `<a href="' + url + '">` | Экранировать URL; запретить `javascript:`; валидировать протокол           |
| `angular-editor.service.ts:397-414`    | YouTube embed: `videoUrl` в `href` и `src` без编码                 | Белый список хостов, `encodeURI`, CSP                                      |
| `angular-editor.component.ts:114-119`  | `rawPaste` + `insertHTML`                                        | Использовать `insertText` или вставлять только после sanitize              |
| `ae-toolbar.component.ts:327-343`      | Upload: только `image/*`, нет лимита размера                     | Лимит байт, проверка magic bytes, запрет SVG с script                      |
| README                                 | `HttpClientModule` обязателен, но не в `peerDependencies`        | Добавить `@angular/common/http` в peer или optional peer                   |


**Пример (createLink):**

```42:48:angular-editor/projects/angular-editor/src/lib/angular-editor.service.ts
  createLink(url: string) {
    if (!url.includes('http')) {
      this.doc.execCommand('createlink', false, url);
    } else {
      const newUrl = '<a href="' + url + '" target="_blank">' + this.selectedText + '</a>';
      this.insertHtml(newUrl);
    }
  }
```

Злоумышленник может передать `"><img src=x onerror=alert(1)>` в prompt URL → вставка через `insertHTML`.

---

### 2.3. Архитектура и связность

- **Смешение ответственности в `AngularEditorService`:** форматирование, HTTP, video oEmbed, DOM Range — файл ~500 строк, сложно тестировать изолированно.
- **Зависимость от `document.execCommand`:** устаревший API; браузеры могут менять поведение без предупреждения.
- **HttpClient вне модуля:** сервис инжектит `HttpClient`, модуль не предоставляет — архитектурный контракт только через README.
- **Не standalone:** при Angular 20+ типичны standalone-компоненты; модуль усложняет tree-shaking и lazy adoption.
- **Мёртвый код:** `filterStyles()` (445–448), `checkSelection()` (143–151) не вызываются — технический долг.

**Расширяемость (плюсы):** `customButtons` template, `toolbarHiddenButtons`, `CustomClass` с режимами `inline`/`block`/`auto` — гибкая кастомизация.

---

### 2.4. Читаемость и best practices


| Файл:строка                                   | Замечание                                                            |
| --------------------------------------------- | -------------------------------------------------------------------- |
| `angular-editor.component.ts:58-59, 239, 258` | Широкое использование `any` для CVA и listeners                      |
| `angular-editor.service.ts:138`               | `executeInNextQueueIteration` — magic delay `1e2` ms без комментария |
| `ae-toolbar.component.ts:269, 280`            | `prompt()` для URL — блокирующий UX, нет валидации                   |
| `angular-editor.component.ts:348`             | `// ToDo move to service` — незавершённый рефакторинг                |
| README API table                              | Опечатки `bolean` в документации конфига                             |


**Устаревший API:** повсеместный `document.execCommand` — MDN помечает deprecated; для долгосрочной поддержки нужен переход на Selection API + явные DOM-операции или обёртка над современным редактором.

---

### 2.5. Тесты, документация, инфраструктура


| Область               | Состояние                             | Пробел                                                               |
| --------------------- | ------------------------------------- | -------------------------------------------------------------------- |
| Unit-тесты компонента | 2 теста (`should create`, `rawPaste`) | Нет sanitize, blur, toggle mode, `writeValue`                        |
| Unit-тесты сервиса    | Хорошее покрытие `createCustomClass`  | Нет `createLink`, `insertHtml`, upload                               |
| CI                    | Тесты при publish tag                 | Нет автоматического lint/test на PR                                  |
| README                | Подробный getting started             | Риски `sanitize: false`, HttpClient не выделен как обязательный peer |
| ESLint                | `.eslintrc.json` в lib                | Не проверялся запуск в сессии                                        |


---

### 2.6. Дополнительные наблюдения

В коде есть TODO по переносу логики из `toggleEditorMode` в сервис; CI запускает тесты в основном при публикации тега. Критичный для WYSIWYG разрыв — **санитизация на выходе CVA, но не на всех путях вставки в DOM** (подробнее в [angular-editor_sanitize_flow.md](./angular-editor_sanitize_flow.md)).

---

## 3. Конкретные примеры кода (поток `sanitize` и вставка HTML)

Полная карта: [angular-editor_sanitize_flow.md](./angular-editor_sanitize_flow.md).

### 3.1. Значение по умолчанию

```88:90:angular-editor/projects/angular-editor/src/lib/config.ts
  uploadUrl: 'v1/image',
  uploadWithCredentials: false,
  sanitize: true,
```

### 3.2. Санитизация при выводе в форму

```223:225:angular-editor/projects/angular-editor/src/lib/editor/angular-editor.component.ts
    if (typeof this.onChange === 'function') {
      this.onChange(this.config.sanitize || this.config.sanitize === undefined ?
        this.sanitizer.sanitize(SecurityContext.HTML, html) : html);
```

### 3.3. Вставка без предварительной очистки (toolbar / сервис)

```88:90:angular-editor/projects/angular-editor/src/lib/angular-editor.service.ts
  insertHtml(html: string): void {

    const isHTMLInserted = this.doc.execCommand('insertHTML', false, html);
```

### 3.4. Заключение

Опция `sanitize` защищает **значение модели** и начальную установку `writeValue`, но **не** закрывает все каналы мутации `contenteditable`. Для приложений, сохраняющих HTML на сервер и отображающих его через `[innerHTML]`, недостаточно полагаться только на sanitize редактора — нужна серверная или повторная санитизация при рендере.

---

## 4. Предложения улучшений

### Срочные (высокий риск)

1. **Исправить `getCustomTags`:** `this.config.customClasses?.forEach` или `?? []` (`angular-editor.component.ts:426`).
2. **Санитизировать перед `insertHtml`/`createLink`/video embed** (`angular-editor.service.ts:42-48, 88-90, 397-414`).
3. **Документировать XSS-риск `sanitize: false`** в README и JSDoc `AngularEditorConfig`.
4. **Обязать уникальный `[id]`** при нескольких редакторах или генерировать id автоматически.

### Среднесрочные

1. Добавить unit-тесты на `sanitize: true/false`, `writeValue` с опасным HTML, `createLink` с malicious URL.
2. Guard в `onTextAreaBlur` и `exec()` на null `parent` / `selection`.
3. Вынести `HttpClient` в `peerDependencies` или `importProvidersFrom` в документации v20+.
4. Включить CI workflow на `pull_request` (lint + `test:lib`).

### Долгосрочные

1. План миграции с `execCommand` на Selection API / современный editing toolkit.
2. Разделить `AngularEditorService` на CommandService, UploadService, EmbedService.
3. Перейти на standalone-компоненты с явным `provideAngularEditor()`.
4. Удалить мёртвый код (`filterStyles`, `checkSelection`, дубли в `saveSelection`).

---

## 5. Итоговый вывод

**Оценка:** библиотека **практична и активно поддерживается** (Angular 20+, CI на релизе, продуманные `CustomClass` mode), но для **неподготовленного к XSS HTML-редактора** остаются значимые пробелы: вставка через `execCommand`, опциональное отключение sanitize, слабое тестирование безопасности.

**Главные риски:** XSS через toolbar/HTML mode; отсутствие санитизации на путях `insertHtml`; падения при неполном config/blur.

**Топ-3 приоритета для maintainers:**

1. Закрыть XSS-векторы на всех путях вставки HTML (не только CVA `onChange`).
2. Исправить краши (`customClasses`, null-safe blur/selection).
3. Расширить тесты и CI на sanitize/upload и PR-проверки.

---

## 6. Приложение: использованные промпты

Анализ выполнен в **Cursor IDE** (режим `agent`, модель `auto`). К запросам подключался контекст через `@docs/angular-editor_MEMORY_BANK.md`, файлы `projects/angular-editor/` и другие артефакты репозитория.

Ниже — **дословные тексты** запросов из журналов `docs/prompts/`. Краткие итоги ответов агента — в тех же файлах, в разделе «Результат».

### Промпт 01 — `[prompt_01.md](./prompts/prompt_01.md)`

```
Скачай репозиторий https://github.com/kolkov/angular-editor
Помоги быстро разобраться: сделай memory bank в docs/angular-editor_MEMORY_BANK.md
(что за проект, папки, главные классы, как подключается, на что смотреть по безопасности и тестам)
```

### Промпт 02 — `[prompt_02.md](./prompts/prompt_02.md)`

```
По memory bank распиши структуру репозитория — какие папки за что отвечают.
Отдельно отметь, что включаем в code review, а что можно не разбирать (demo и т.п.).
```

### Промпт 03 — `[prompt_03.md](./prompts/prompt_03.md)`

```
Где точка входа библиотеки? Проследи цепочку от импорта модуля до <angular-editor> в шаблоне.
Нужны конкретные файлы и строки.
```

### Промпт 04 — `[prompt_04.md](./prompts/prompt_04.md)`

```
Поищи в projects/angular-editor логические баги: contenteditable, синхронизация с формами,
blur/focus, переключение HTML/visual, несколько редакторов на странице.
Оформи таблицей — файл:строка, в чём баг, насколько критично.
```

### Промпт 05 — `[prompt_05.md](./prompts/prompt_05.md)`

```
Отдельно пройдись по безопасности angular-editor: sanitize, innerHTML, вставка HTML и картинок,
upload. Объясни риски простым языком, укажи файл и строку.
```

### Промпт 06 — `[prompt_06.md](./prompts/prompt_06.md)`

```
Как тебе архитектура библиотеки — разделение компонент/toolbar/сервис, дубли кода,
насколько удобно расширять (custom buttons, классы)? Уместно ли для Angular 20+?
```

### Промпт 07 — `[prompt_07.md](./prompts/prompt_07.md)`

```
Посмотри читаемость и best practices в lib: any, длинные методы, execCommand, TODO в коде.
Формулировки так, чтобы понял человек без опыта в rich-text редакторах.
```

### Промпт 08 — `[prompt_08.md](./prompts/prompt_08.md)`

```
Что с тестами и CI? Хватает ли покрытия для sanitize, upload, форм? README совпадает с API?
```

### Промпт 09 — `[prompt_09.md](./prompts/prompt_09.md)`

```
Хочу подробнее разобрать опцию sanitize — как HTML попадает в редактор и обратно в модель.
Сохрани разбор в docs/angular-editor_sanitize_flow.md с таблицами и примерами из кода.
```

### Промпт 10 — `[prompt_10.md](./prompts/prompt_10.md)`

```
Собери рекомендации по улучшению: что срочно, что можно позже, что на перспективу.
К каждому пункту — отсылка к месту в коде.
```

### Промпт 11 — `[prompt_11.md](./prompts/prompt_11.md)`

```
Напиши итоговый вывод по ревью angular-editor: общее впечатление, главные риски,
три приоритета для авторов. Текст для проверяющего, который не Angular-разработчик.
```

### Промпт 12 — `[prompt_12.md](./prompts/prompt_12.md)`

```
Собери итоговый отчёт code review в docs/angular-editor_review.md —
как в шаблоне @docs/result_template.md: описание проекта, проблемы по группам,
примеры кода (в т.ч. sanitize), рекомендации, вывод, список промптов в конце.
Каждое замечание с файлом и строкой.
```

### Промпт 13 — `[prompt_13.md](./prompts/prompt_13.md)`

```
создай документ на основе @docs/result_template.docx и заполни его данными из отчета @docs/angular-editor_review.md
```

### Промпт 14 — `[prompt_14.md](./prompts/prompt_14.md)`

```
замени имя на Максимов Андрей
```

### Промпт 15 — `[prompt_15.md](./prompts/prompt_15.md)`

```
опиши в @README.md в кратком виде что сделано, ссылки на задание, промпты и резльтаты в обоих форматах
```

