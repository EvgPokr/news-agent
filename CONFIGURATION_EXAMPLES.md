# Примеры конфигурации для различных типов EdTech компаний

## 1. Компания по математическому образованию (K-8)

```python
# config.py

COMPANY_NAME = "MathGenius AI"
COMPANY_FOCUS = "AI-powered adaptive math learning platform for elementary and middle school students (K-8)"

NEWS_SOURCES = {
    "newsapi": {
        "enabled": True,
        "keywords": [
            "math education grant",
            "elementary school technology",
            "middle school STEM",
            "K-8 digital learning",
            "mathematics software",
            "adaptive learning grant",
        ],
    },
}

RELEVANCE_CRITERIA = {
    "min_grant_amount": 15000,
    "relevant_keywords": [
        "mathematics",
        "math",
        "algebra",
        "geometry",
        "numeracy",
        "adaptive learning",
        "personalized learning",
        "AI tutor",
        "STEM",
    ],
    "target_grades": ["K-8", "elementary", "middle school"],
}
```

---

## 2. Платформа для обучения программированию

```python
# config.py

COMPANY_NAME = "CodeKids Academy"
COMPANY_FOCUS = "Coding and computer science education platform for K-12 students"

NEWS_SOURCES = {
    "newsapi": {
        "enabled": True,
        "keywords": [
            "computer science education grant",
            "coding school program",
            "STEM technology grant",
            "computer lab funding",
            "CS education RFP",
            "technology curriculum grant",
        ],
    },
}

RELEVANCE_CRITERIA = {
    "min_grant_amount": 20000,
    "relevant_keywords": [
        "coding",
        "programming",
        "computer science",
        "CS education",
        "computational thinking",
        "software development",
        "Python",
        "JavaScript",
        "robotics",
        "maker space",
    ],
    "target_grades": ["K-12", "elementary", "middle school", "high school"],
}
```

---

## 3. Платформа для изучения языков

```python
# config.py

COMPANY_NAME = "LinguaLearn"
COMPANY_FOCUS = "Digital language learning platform with AI-powered conversation practice"

NEWS_SOURCES = {
    "newsapi": {
        "enabled": True,
        "keywords": [
            "language learning grant",
            "ESL program funding",
            "bilingual education grant",
            "world language technology",
            "foreign language software",
        ],
    },
}

RELEVANCE_CRITERIA = {
    "min_grant_amount": 10000,
    "relevant_keywords": [
        "language learning",
        "ESL",
        "ELL",
        "bilingual",
        "Spanish",
        "French",
        "world languages",
        "foreign language",
        "translation",
        "language acquisition",
    ],
    "target_grades": ["K-12", "elementary", "middle school", "high school"],
}
```

---

## 4. Платформа для чтения и грамотности

```python
# config.py

COMPANY_NAME = "ReadSmart"
COMPANY_FOCUS = "AI-powered reading comprehension and literacy platform for elementary students"

NEWS_SOURCES = {
    "newsapi": {
        "enabled": True,
        "keywords": [
            "literacy grant",
            "reading program funding",
            "elementary education grant",
            "early literacy technology",
            "reading intervention",
        ],
    },
}

RELEVANCE_CRITERIA = {
    "min_grant_amount": 10000,
    "relevant_keywords": [
        "reading",
        "literacy",
        "comprehension",
        "phonics",
        "vocabulary",
        "fluency",
        "early learning",
        "intervention",
        "ELA",
        "English Language Arts",
    ],
    "target_grades": ["K-5", "elementary", "primary"],
}
```

---

## 5. Платформа для науки и лабораторных работ

```python
# config.py

COMPANY_NAME = "VirtualLab Science"
COMPANY_FOCUS = "Virtual science laboratory and simulation platform for middle and high school"

NEWS_SOURCES = {
    "newsapi": {
        "enabled": True,
        "keywords": [
            "science education grant",
            "STEM lab funding",
            "virtual lab technology",
            "science curriculum grant",
            "laboratory equipment grant",
        ],
    },
}

RELEVANCE_CRITERIA = {
    "min_grant_amount": 25000,
    "relevant_keywords": [
        "science",
        "laboratory",
        "lab",
        "biology",
        "chemistry",
        "physics",
        "STEM",
        "experiments",
        "virtual lab",
        "simulation",
    ],
    "target_grades": ["6-12", "middle school", "high school"],
}
```

---

## 6. Платформа для специального образования

```python
# config.py

COMPANY_NAME = "InclusiveEd Tech"
COMPANY_FOCUS = "Assistive technology and adaptive learning for students with special needs"

NEWS_SOURCES = {
    "newsapi": {
        "enabled": True,
        "keywords": [
            "special education grant",
            "assistive technology funding",
            "inclusive education grant",
            "accessibility technology",
            "IEP software grant",
        ],
    },
}

RELEVANCE_CRITERIA = {
    "min_grant_amount": 15000,
    "relevant_keywords": [
        "special education",
        "assistive technology",
        "accessibility",
        "inclusive",
        "IEP",
        "504",
        "learning disabilities",
        "adaptive",
        "differentiated instruction",
        "universal design",
    ],
    "target_grades": ["K-12", "elementary", "middle school", "high school"],
}
```

---

## 7. Платформа для оценки и аналитики

```python
# config.py

COMPANY_NAME = "AssessmentPro"
COMPANY_FOCUS = "Data-driven assessment and analytics platform for K-12 schools"

NEWS_SOURCES = {
    "newsapi": {
        "enabled": True,
        "keywords": [
            "assessment technology grant",
            "data analytics education",
            "student assessment software",
            "formative assessment grant",
            "education data system",
        ],
    },
}

RELEVANCE_CRITERIA = {
    "min_grant_amount": 20000,
    "relevant_keywords": [
        "assessment",
        "testing",
        "analytics",
        "data",
        "formative",
        "summative",
        "benchmark",
        "progress monitoring",
        "student information system",
        "dashboard",
    ],
    "target_grades": ["K-12", "elementary", "middle school", "high school"],
}
```

---

## 8. Платформа для карьерного и технического образования (CTE)

```python
# config.py

COMPANY_NAME = "CareerPath Tech"
COMPANY_FOCUS = "Career and technical education platform for high school and community college"

NEWS_SOURCES = {
    "newsapi": {
        "enabled": True,
        "keywords": [
            "CTE grant",
            "career technical education",
            "vocational education grant",
            "workforce development",
            "career readiness technology",
        ],
    },
}

RELEVANCE_CRITERIA = {
    "min_grant_amount": 30000,
    "relevant_keywords": [
        "CTE",
        "career technical",
        "vocational",
        "workforce",
        "career readiness",
        "job training",
        "industry certification",
        "apprenticeship",
        "skilled trades",
    ],
    "target_grades": ["9-12", "high school", "community college"],
}
```

---

## Дополнительные настройки

### Настройка весов приоритизации

```python
# Для компаний, фокусирующихся на крупных контрактах
PRIORITY_WEIGHTS = {
    "grant_amount": 0.5,        # Больший вес на сумму
    "tech_relevance": 0.3,
    "timeline_urgency": 0.1,
    "geographic_fit": 0.1,
}

# Для компаний с географическим фокусом
PRIORITY_WEIGHTS = {
    "grant_amount": 0.2,
    "tech_relevance": 0.3,
    "timeline_urgency": 0.2,
    "geographic_fit": 0.3,      # Больший вес на географию
}
```

### Добавление специализированных RSS каналов

```python
NEWS_SOURCES = {
    "rss_feeds": {
        "enabled": True,
        "feeds": [
            # Общие образовательные новости
            "https://www.k12dive.com/feeds/news/",
            "https://www.edsurge.com/news.rss",
            "https://www.educationnext.org/feed/",
            
            # Специализированные по STEM
            "https://www.stemconnector.com/feed/",
            
            # Государственные гранты
            "https://www.ed.gov/feed",
            
            # Добавьте RSS каналы департаментов образования штатов
            "https://www.cde.ca.gov/nr/ne/yr21/rss.xml",  # California
            "https://tea.texas.gov/rss.xml",               # Texas
        ],
    },
}
```

### Настройка для конкретных штатов

```python
# Если ваша компания работает только в определенных штатах
TARGET_STATES = ["CA", "TX", "NY", "FL", "IL"]

# Добавьте в RELEVANCE_CRITERIA
RELEVANCE_CRITERIA = {
    # ... другие критерии
    "target_states": TARGET_STATES,
}
```

---

## Советы по оптимизации

1. **Начните с широких критериев**, затем сужайте на основе результатов
2. **Мониторьте процент релевантности** (должен быть 10-30%)
3. **Регулярно обновляйте ключевые слова** на основе найденных возможностей
4. **Настройте минимальную сумму гранта** в соответствии с вашим средним контрактом
5. **Добавляйте RSS каналы** департаментов образования целевых штатов


