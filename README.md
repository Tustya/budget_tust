# Budget Tust

Telegram-бот для учёта расходов: сохраняет транзакции из топиков чата в Google Таблицы и выдаёт сводку за период по команде `/stats`.

## Возможности

- **Запись расходов** — сообщение в топике формата `1000 продукты` добавляется в лист таблицы (дата, категория по топику, сумма, описание).
- **Статистика** — в личке: `/stats <дней>` (1–365) — итог и разбивка по категориям.

## Требования

- Python 3.12+
- Аккаунт Google с включённым Google Sheets API и сервисный аккаунт (JSON-ключ).
- Telegram-бот (токен от [@BotFather](https://t.me/BotFather)).

## Установка

```bash
git clone <repo-url>
cd budget_tust
python -m venv .venv
source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

## Конфигурация

Создайте `.env` в корне проекта:

```env
# Telegram
TELEGRAM_BOT_TOKEN=your_bot_token

# Google Sheets
GOOGLE_SERVICE_ACCOUNT_JSON_PATH=path/to/service_account.json
GOOGLE_SPREADSHEET_ID=your_spreadsheet_id
GOOGLE_WORKSHEET_NAME=Операции
```

- **TELEGRAM_BOT_TOKEN** — токен бота.
- **GOOGLE_SERVICE_ACCOUNT_JSON_PATH** — путь к JSON-файлу ключа сервисного аккаунта.
- **GOOGLE_SPREADSHEET_ID** — ID таблицы (из URL).
- **GOOGLE_WORKSHEET_NAME** — имя листа (по умолчанию `Операции`).

Таблица должна содержать лист с колонками: дата, категория, сумма, описание (заголовок может быть на первой строке).

## Запуск

```bash
python main.py
```

Логи пишутся в `bot.log` и в консоль.

## Маппинг топиков

Категория берётся из `core/topic.json`: ключ — ID топика в чате, значение — название категории. Пример:

```json
{
  "2": "Дом",
  "4": "Продукты",
  "6": "Кафе"
}
```

При неизвестном топике подставляется «Топик не найден».

## Структура проекта

```
budget_tust/
├── main.py              # Точка входа, сборка бота и polling
├── config.py            # Переменные окружения и validate_config()
├── logger_setup.py      # Настройка логгера
├── bot/
│   ├── router.py        # Роутер и подключение хендлеров
│   ├── middlewares.py   # ExpenseServiceMiddleware
│   └── handlers/
│       ├── transaction.py  # Сообщения в топике → запись в таблицу
│       └── stats.py        # /stats — итоги за период
├── core/
│   ├── topic.json       # topic_id → категория
│   ├── topics.py        # get_topic_name()
│   └── transaction_parser.py  # Парсинг "1000 продукты"
└── google_sheets/
    ├── client.py        # SpreadSheetClient (gspread)
    └── sheets_client.py # ExpenseSheetService
```

## Формат транзакции

В топике: одна строка — сумма и опционально описание через пробел, например `1000 продукты` или `500`. Команды (начинающиеся с `/`) не обрабатываются как транзакции.
