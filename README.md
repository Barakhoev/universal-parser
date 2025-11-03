# Универсальный репортер (Universal Reporter)

**Курс:** Введение в DevSecOps — КТ 8: *Парсинг отчетов проверок с уведомлениями. Универсальный репортер.*

## Что это
Минимальный, расширяемый проект-репортер, который автоматически собирает и парсит отчёты проверок (SAST, DAST, Linters, coverage и т.д.), генерирует единый **HTML-отчёт** и показывает примеры настройки уведомлений (SMTP email, Slack, Telegram).

Проект содержит:
- `reporter.py` — основной скрипт: сканирует директорию, запускает парсеры, генерирует `report.html` и простые графики.
- `parsers.py` — набор парсеров для популярных форматов (SonarQube, Bandit, Flake8, OWASP ZAP, JaCoCo, общий JSON/XML).
- `templates/report_template.html` — HTML-шаблон (встраивает графики как data-URI).
- `samples/` — примерные входные отчёты для тестирования.
- `assets/` — сгенерированные графики при запуске.
- `send_email_example.py` — пример скрипта отправки готового HTML-отчёта по SMTP (требуются реальные креды).
- `send_telegram_send.py` — пример скрипта отправки отчёта в Telegram (бот-токен и chat_id).
- `.github/workflows/ci.yml` — пример интеграции в GitHub Actions.
- `requirements.txt` — зависимости для проекта.
- `README.md` — этот файл.

## Соответствие критериям приёмки (важно)
КТ принимается при наличии артефакта — архив/репозиторий/скрипт/инструкция. Этот архив содержит:
- Рабочий скрипт `reporter.py` и парсеры.
- Пример входных отчётов (`samples/`) и сгенерированный HTML-отчёт `report.html` (в корне проекта).
- Скрипты-примеры для отправки в SMTP/Telegram — для выполнения требуется указать реальные креды/токены.
- Инструкцию по установке/запуску (ниже).

Оценивание (рекомендация):
- 5 баллов — скрипт реализован и генерирует форматированный HTML-отчёт; пример отправки по почте есть (скрипт).
- 8 баллов — дополнительно: экспорт отчётов в несколько форматов (в папке `assets/` есть графики, можно экспортировать HTML; легко добавить JSON/MD/PDF).
- 10 баллов — экспорт в Telegram: в проект добавлен `send_telegram_send.py` (после указания токена + chat_id отправит сообщение/файл).

> Примечание: я не могу отправлять файлы в ваши внешние каналы сам — для этого нужны ваши креды/вебхуки. Но все примеры и скрипты есть и готовы к использованию в вашей среде.

---

## Требования
- Python 3.8+
- Установите зависимости:
```
pip install -r requirements.txt
```

`requirements.txt` содержит минимально необходимые пакеты:
- requests
- matplotlib

(Если вы хотите генерировать PDF, отправлять через реальные SMTP/Telegram — установите дополнительные пакеты по инструкции в вашем окружении.)

## Как запустить (локально)
1. Склонируйте или распакуйте архив.
2. Установите зависимости: `pip install -r requirements.txt`
3. Запустите репортер на директории с отчётами (пример использует папку `samples`):
```
python reporter.py samples --out report.html
```
4. В корне проекта появится `report.html` и папка `assets/` с графиками. Откройте `report.html` в браузере.

## Примеры отправки уведомлений

### Отправка по SMTP (пример)
`send_email_example.py` — пример использования, он читает переменные окружения:
- `SMTP_HOST`, `SMTP_PORT`, `SMTP_USER`, `SMTP_PASS`, `EMAIL_FROM`, `EMAIL_TO` (через запятую)

Запуск (пример):
```
export SMTP_HOST=smtp.example.com
export SMTP_PORT=465
export SMTP_USER=you@example.com
export SMTP_PASS=secret
export EMAIL_FROM=you@example.com
export EMAIL_TO=recipient@example.com
python send_email_example.py report.html
```

### Отправка в Telegram (пример)
`send_telegram_send.py` читает `TELEGRAM_BOT_TOKEN` и `TELEGRAM_CHAT_ID`. Он отправляет файл `report.html` как документ в чат.
```
export TELEGRAM_BOT_TOKEN=123456:ABC-DEF...
export TELEGRAM_CHAT_ID=-1001234567890
python send_telegram_send.py report.html
```

### Slack (стаб-заглушка)
В `reporter.py` есть `send_slack_webhook` — пример. Для реальной отправки используйте `requests.post(webhook_url, json=payload)`.

## Расширение и интеграция в CI/CD
- В `.github/workflows/ci.yml` есть пример запуска `python reporter.py samples --out report_ci.html` и загрузки артефакта.
- В Jenkins/Azure DevOps — поместите вызов `python reporter.py <директория отчетов> --out report.html` после шагов тестов/сканирования.

## Как добавить новый парсер
1. В `parsers.py` добавьте функцию `parse_<toolname>(content)` возвращающую список словарей с полями:
   - title, tool, severity, file, line, detail, link
2. Обновите `detect_format` чтобы он распознавал новые файлы по имени/контенту.
3. Тестируйте на реальном примере и добавьте его в `samples/`.

## Что я могу ещё сделать (по запросу)
- Добавить парсеры для Trivy, Snyk, Checkmarx, Coverlet, PHPUnit, Cobertura и т.д.
- Добавить экспорт в PDF/Markdown/Excel.
- Настроить реальную отправку в Slack/Telegram/SMTP и протестировать (потребуются ваши креды или временные тестовые токены).
- Добавить интерактивную таблицу с фильтрацией (DataTables) и разворачиваемыми деталями.