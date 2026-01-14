# 📂 Структура файлов проекта News Agent

## 📋 Корневые файлы

### Основные исполняемые файлы

| Файл | Назначение | Команда запуска |
|------|-----------|-----------------|
| `main.py` | Главный файл для запуска агента | `python main.py` |
| `web_app.py` | Веб-интерфейс для просмотра результатов | `python web_app.py` |
| `init_db.py` | Инициализация базы данных | `python init_db.py` |
| `export_csv.py` | Экспорт возможностей в CSV | `python export_csv.py` |
| `view_stats.py` | Просмотр статистики в консоли | `python view_stats.py` |

### Конфигурационные файлы

| Файл | Назначение |
|------|-----------|
| `config.py` | Основная конфигурация системы |
| `requirements.txt` | Список Python зависимостей |
| `.gitignore` | Игнорируемые Git файлы |
| `.cursorignore` | Игнорируемые Cursor файлы |

### Оркестрация

| Файл | Назначение |
|------|-----------|
| `orchestrator.py` | Координирует работу всех агентов |

---

## 📚 Документация

| Файл | Описание | Для кого |
|------|----------|----------|
| `README.md` | Общее описание проекта | Все |
| `QUICKSTART.md` | Быстрый старт за 5 минут | Новые пользователи |
| `SETUP_GUIDE.md` | Детальная инструкция по установке | Новые пользователи |
| `USAGE_EXAMPLES.md` | Примеры использования и сценарии | Пользователи |
| `CONFIGURATION_EXAMPLES.md` | Примеры настройки для разных EdTech | Пользователи |
| `DEPLOYMENT.md` | Развертывание на серверах | DevOps/Админы |
| `PROJECT_SUMMARY.md` | Итоговое резюме проекта | Все |
| `FILE_STRUCTURE.md` | Этот файл - описание структуры | Разработчики |

---

## 🤖 Директория `agents/`

AI-агенты для анализа новостей

| Файл | Класс | Назначение |
|------|-------|-----------|
| `__init__.py` | - | Экспорт агентов |
| `relevance_agent.py` | `RelevanceAnalyzer` | Анализирует релевантность новостей для EdTech |
| `enrichment_agent.py` | `DataEnricher` | Извлекает детальную информацию о грантах |
| `scoring_agent.py` | `OpportunityScorer` | Оценивает приоритет возможностей |

### Workflow агентов:

```
NewsArticle 
    → RelevanceAnalyzer (релевантна?)
        → DataEnricher (извлечь детали)
            → OpportunityScorer (оценить приоритет)
                → GrantOpportunity
```

---

## 📰 Директория `collectors/`

Модули для сбора новостей из различных источников

| Файл | Класс | Источник |
|------|-------|----------|
| `__init__.py` | - | Экспорт коллекторов |
| `base_collector.py` | `BaseCollector` | Базовый класс для всех коллекторов |
| `news_api_collector.py` | `NewsAPICollector` | Сбор через News API |
| `rss_collector.py` | `RSSCollector` | Сбор через RSS каналы |

### Добавление нового коллектора:

1. Наследуйтесь от `BaseCollector`
2. Реализуйте метод `collect()`
3. Добавьте в `collectors/__init__.py`
4. Добавьте в `orchestrator.py`

---

## 💾 Директория `models/`

Модели данных (SQLAlchemy + Pydantic)

| Файл | Модели | Назначение |
|------|--------|-----------|
| `__init__.py` | - | Экспорт моделей |
| `news.py` | `NewsArticle`, `GrantOpportunity` | Модели БД и схемы валидации |

### Основные модели:

**NewsArticle** (новостная статья):
- `id`, `title`, `url`, `source`
- `published_date`, `content`
- `processed`, `is_relevant`

**GrantOpportunity** (возможность для аутрича):
- Информация об организации
- Детали гранта
- Контактная информация
- Оценка приоритета
- AI обоснование

---

## 🗄️ Директория `database/`

Управление базой данных

| Файл | Функции | Назначение |
|------|---------|-----------|
| `__init__.py` | - | Экспорт функций БД |
| `connection.py` | `init_db()`, `get_db()` | Подключение и инициализация БД |

### База данных:

- **По умолчанию**: SQLite (`news_agent.db`)
- **Production**: PostgreSQL (настраивается в `.env`)

---

## 🌐 Директория `web/`

Веб-интерфейс для просмотра результатов

### Структура:

```
web/
├── __init__.py
└── templates/
    ├── base.html       # Базовый шаблон
    ├── index.html      # Главная страница (список)
    └── detail.html     # Детальная страница
```

### Технологии:
- **Backend**: FastAPI
- **Templates**: Jinja2
- **Styling**: Чистый CSS (без фреймворков)

### Страницы:

| URL | Шаблон | Описание |
|-----|--------|----------|
| `/` | `index.html` | Список всех возможностей с фильтрами |
| `/opportunity/{id}` | `detail.html` | Детальная информация о возможности |
| `/api/stats` | JSON | API для получения статистики |

---

## 📊 Диаграмма зависимостей

```
main.py
  └── orchestrator.py
      ├── collectors/
      │   ├── NewsAPICollector
      │   └── RSSCollector
      └── agents/
          ├── RelevanceAnalyzer
          ├── DataEnricher
          └── OpportunityScorer
              └── models/
                  ├── NewsArticle
                  └── GrantOpportunity
                      └── database/
                          └── SQLite/PostgreSQL

web_app.py
  └── models/
      └── database/
```

---

## 🔄 Поток данных

```
1. Сбор новостей
   News API / RSS → NewsAPICollector / RSSCollector
   → NewsArticle (БД)

2. Анализ релевантности
   NewsArticle → RelevanceAnalyzer (GPT-4)
   → relevance_data (is_relevant, confidence)

3. Обогащение данных
   NewsArticle + relevance_data → DataEnricher (GPT-4)
   → enriched_data (organization, grant details, contacts)

4. Оценка приоритета
   enriched_data + relevance_data → OpportunityScorer (GPT-4)
   → scoring_data (priority, score, recommendations)

5. Сохранение возможности
   enriched_data + scoring_data → GrantOpportunity (БД)

6. Просмотр в веб-интерфейсе
   GrantOpportunity → web_app.py → HTML
```

---

## 🛠️ Утилиты

### `export_csv.py`

Экспортирует возможности в CSV файл.

**Опции:**
- `--priority high/medium/low` - фильтр по приоритету
- `--not-contacted` - только необработанные
- `--contacted` - только обработанные
- `-o filename.csv` - имя выходного файла

**Пример:**
```bash
python export_csv.py --priority high --not-contacted -o high_priority.csv
```

### `view_stats.py`

Показывает статистику в консоли.

**Выводит:**
- Количество статей (всего, обработано, релевантных)
- Количество возможностей (по приоритетам)
- Топ-10 штатов
- Средние суммы грантов
- Последние 5 возможностей
- Активность за последние 7 дней

---

## 📝 Переменные окружения (.env)

```env
# Обязательные
OPENAI_API_KEY=sk-...           # OpenAI API ключ

# Рекомендуемые
NEWS_API_KEY=...                # News API ключ

# Опциональные
DATABASE_URL=sqlite:///./news_agent.db
COMPANY_NAME=Your EdTech Company
COMPANY_FOCUS=digital learning, K-12
```

---

## 🔧 Конфигурация (config.py)

### Основные секции:

1. **Базовые настройки**
   - `BASE_DIR`, `DATABASE_URL`
   - `OPENAI_API_KEY`, `NEWS_API_KEY`

2. **Информация о компании**
   - `COMPANY_NAME`, `COMPANY_FOCUS`

3. **Источники новостей**
   - `NEWS_SOURCES` (News API, RSS feeds)

4. **Настройки AI**
   - `AI_MODEL`, `AI_TEMPERATURE`

5. **Критерии релевантности**
   - `RELEVANCE_CRITERIA` (min_grant_amount, keywords)

6. **Приоритизация**
   - `PRIORITY_WEIGHTS` (веса для оценки)

7. **Лимиты**
   - `MAX_NEWS_PER_RUN`, `MAX_DAYS_LOOKBACK`

---

## 📦 Зависимости (requirements.txt)

### Основные категории:

1. **AI Framework**
   - `crewai`, `langchain`, `openai`

2. **News Collection**
   - `feedparser`, `requests`, `beautifulsoup4`, `newsapi-python`

3. **Data Processing**
   - `pydantic`, `pandas`

4. **Database**
   - `sqlalchemy`, `alembic`

5. **Web Interface**
   - `fastapi`, `uvicorn`, `jinja2`

---

## 🎯 Точки входа

### Для пользователей:

1. **Первый запуск**: `python init_db.py` → `python main.py`
2. **Просмотр результатов**: `python web_app.py`
3. **Регулярный мониторинг**: `python main.py --monitor --interval 3600`

### Для разработчиков:

1. **Добавление коллектора**: `collectors/new_collector.py`
2. **Изменение моделей**: `models/news.py`
3. **Настройка агентов**: `agents/*.py`
4. **Изменение UI**: `web/templates/*.html`

---

## 📈 Размер проекта

```
Всего файлов:        ~25
Строк кода:          ~2,500
Документация:        ~3,000 строк
AI агентов:          4
Коллекторов:         2
Веб-страниц:         3
```

---

## 🚀 Быстрая навигация

**Хочу настроить под свою компанию:**
→ `config.py` + `CONFIGURATION_EXAMPLES.md`

**Хочу добавить новый источник новостей:**
→ `collectors/` + `config.py` (NEWS_SOURCES)

**Хочу изменить критерии релевантности:**
→ `config.py` (RELEVANCE_CRITERIA)

**Хочу изменить веб-интерфейс:**
→ `web/templates/` + `web_app.py`

**Хочу развернуть на сервере:**
→ `DEPLOYMENT.md`

**Проблемы с установкой:**
→ `SETUP_GUIDE.md`

---

## 💡 Советы

1. **Начните с `QUICKSTART.md`** для быстрого старта
2. **Изучите `CONFIGURATION_EXAMPLES.md`** для настройки
3. **Используйте `view_stats.py`** для мониторинга
4. **Читайте `USAGE_EXAMPLES.md`** для вдохновения
5. **Следуйте `DEPLOYMENT.md`** для production

---

**Структура продумана для легкого расширения и поддержки!** 🎉


