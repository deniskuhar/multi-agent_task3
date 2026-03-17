# Research Agent

Інтерактивний CLI-агент для ресерчу, побудований на LangChain/LangGraph. Агент самостійно викликає tools, читає джерела, збирає факти та генерує структурований Markdown-звіт.

## Структура проєкту

```text
homework-lesson-3/
├── main.py
├── agent.py
├── tools.py
├── config.py
├── requirements.txt
├── example_output/
│   └── report.md
└── README.md
```

## Що вміє агент

- працює в інтерактивному REPL-режимі через `python main.py`
- підтримує зв'язний діалог у межах однієї сесії через `MemorySaver`
- має tools `web_search`, `read_url`, `write_report`
- показує покрокові виклики tools у консолі
- обрізає великі tool outputs, щоб не переповнювати контекст
- зберігає фінальний звіт у `output/`
- підтримує команду `new` для нового діалогу

## Встановлення

1. Створіть і активуйте віртуальне середовище.
2. Встановіть залежності:

```bash
pip install -r requirements.txt
```

3. Створіть `.env` на основі шаблону:

```bash
cp .env.example .env
```

4. Додайте API ключ:

```env
OPENAI_API_KEY=your_api_key_here
MODEL_NAME=gpt-4o-mini
```

## Запуск

```bash
python main.py
```

Після запуску доступні команди:
- `exit` або `quit` — завершити роботу
- `new` — почати нову сесію без попередньої пам'яті

## Архітектура

### `main.py`
Точка входу. Підіймає термінальний REPL, обробляє службові команди та відправляє повідомлення агенту.

### `agent.py`
Налаштовує:
- модель `ChatOpenAI`
- `create_react_agent`
- список tools
- `MemorySaver` для зв'язного діалогу

### `tools.py`
Містить реалізації:
- `web_search(query: str) -> list[dict]`
- `read_url(url: str) -> str`
- `write_report(filename: str, content: str) -> str`

### `config.py`
Містить:
- `Settings` на базі Pydantic Settings
- system prompt
- константи для truncation, output paths та max iterations

## Приклад сценарію

```text
You: Порівняй три підходи до побудови RAG: naive, sentence-window та parent-child retrieval

[web_search] ...
[read_url] ...
[write_report] research_report.md
```

На виході агент повертає Markdown-звіт і зберігає його у `output/research_report.md`.

## Примітки

- `ddgs` використовується для пошуку без окремого search API key
- `trafilatura` витягує основний текст сторінки без HTML-шуму
- якщо сайт недоступний або текст не витягується, tool повертає текст помилки замість падіння програми
