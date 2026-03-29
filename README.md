# 🚀 InVision U — AI Screening System

AI-система первичного отбора кандидатов для inVision U.  
Помогает приёмной комиссии выявлять лидерский потенциал, находить скрытые таланты и принимать объективные решения.

---

## 💡 Как работает система

```
Кандидат
   │
   ├── Telegram бот ──┐
   └── Веб-чат ───────┤
                      ▼
              AI Intake Agent
              (6-7 вопросов)
                      │
                      ▼
             Scoring Engine
           (Claude API анализ)
                      │
              ┌───────┴────────┐
              ▼                ▼
        Insight Report    Growth Type
        (объяснение)    (тип потенциала)
                      │
                      ▼
              Dashboard (Streamlit)
                      │
                      ▼
              Комиссия принимает решение
              (Human-in-the-Loop)
```

---

## 🧠 Ключевые компоненты

### 1. AI Intake Agent
Интерактивный чат-бот который встречает кандидата и проводит мини-интервью.
- Задаёт 6-7 вопросов про мотивацию, цели, опыт и лидерство
- Работает в Telegram и веб-интерфейсе
- Фильтрует неподходящих кандидатов на раннем этапе

### 2. Scoring Engine (`core/scoring_engine.py`)
Анализирует ответы кандидата через Claude API и выставляет оценки по 4 критериям:
- **Leadership** — лидерский потенциал и инициативность
- **Motivation** — глубина и осознанность мотивации
- **Growth Mindset** — готовность учиться и расти
- **Clarity** — чёткость мышления и формулировок

### 3. Growth Type Classifier
Определяет тип потенциала кандидата:
- 🚀 **High Growth Potential** — высокий потенциал, возможно скрытый талант
- 🔥 **Execution-driven** — ориентирован на результат
- 🧠 **Analytical** — сильное аналитическое мышление
- 🌱 **Early-stage talent** — ранний этап, нужна поддержка

### 4. Insight Report (Explainable AI)
Понятный отчёт для комиссии:
- Сильные стороны кандидата
- Риски и зоны роста
- Рекомендация для комиссии
- Флаг "скрытого таланта" — кандидаты которые скромно себя описывают, но показывают реальный потенциал

### 5. Dashboard
Веб-интерфейс для приёмной комиссии:
- Список всех кандидатов с рейтингом
- Детальный breakdown оценки
- Кнопки Approve / Reject / Flag
- Сравнение кандидатов

---

## 🛠 Технологический стек

| Компонент | Технология |
|---|---|
| AI / LLM | Claude API (claude-sonnet-4-5) |
| Backend | FastAPI + Python |
| Telegram бот | aiogram 3 |
| Dashboard | Streamlit |
| База данных | SQLite / JSON |
| Деплой | Render / Railway |

---

## 🚀 Быстрый старт

### 1. Клонируй репозиторий
```bash
git clone https://github.com/your-username/invision-ai-screening.git
cd invision-ai-screening
```

### 2. Установи зависимости
```bash
pip install -r requirements.txt
```

### 3. Настрой окружение
```bash
cp .env.example .env
# Открой .env и вставь свой ANTHROPIC_API_KEY
```

### 4. Запусти Scoring Engine
```bash
python core/scoring_engine.py
```

> **Без API ключа** система работает в MOCK режиме — возвращает тестовые данные. Идеально для разработки и демонстрации.

---

## 📁 Структура проекта

```
invision-ai-screening/
├── core/
│   └── scoring_engine.py    # AI оценка кандидатов
├── bot/
│   └── telegram_bot.py      # Telegram Intake Agent
├── dashboard/
│   └── app.py               # Streamlit дашборд
├── data/                    # Результаты оценок (gitignored)
├── docs/                    # Документация
├── .env.example             # Шаблон переменных окружения
├── requirements.txt
└── README.md
```

---

## ⚖️ Принципы системы

- ✅ **Explainable AI** — комиссия всегда видит почему такая оценка
- ✅ **Human-in-the-Loop** — финальное решение всегда за человеком
- ✅ **Hidden Talent Detection** — система находит сильных кандидатов которые слабее себя описали
- ✅ **Anti-bias** — оценка по потенциалу, а не по умению "продать себя"
- ✅ **No black box** — каждый балл объяснён

---

## 👥 Команда

Разработано для хакатона inVision U × inDrive
