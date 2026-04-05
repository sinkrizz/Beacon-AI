import os
import json
from datetime import datetime
from dotenv import load_dotenv
from groq import Groq

ALLOWED_GROWTH_TYPES = {
    "🚀 Visionary Leader",
    "🔥 Execution-Driven",
    "🧠 Analytical Mind",
    "🌱 Steady Learner",
    "🚫 Low Signal Candidate",
}

load_dotenv()

api_key = os.getenv("GROQ_API_KEY")
if not api_key:
    raise ValueError("GROQ_API_KEY не найден в .env")

client = Groq(api_key=api_key)

SCORING_PROMPT = """
Ты — экспертная система Beacon AI для оценки абитуриентов inVision U.
Проанализируй ответы кандидата {name}.

ДАННЫЕ ДЛЯ АНАЛИЗА:
{answers_formatted}

ИНСТРУКЦИЯ ПО КЛАССИФИКАЦИИ (ТОЛЬКО ДЛЯ ТЕБЯ):
Используй эти внутренние критерии для выбора growth_type, но НЕ выводи их в финальный текст:
- 🚀 Visionary Leader: Акцент на стратегии, будущем и масштабировании.
- 🔥 Execution-Driven: Акцент на действиях, дедлайнах, ответственности и доведении задач до результата.
- 🧠 Analytical Mind: Акцент на логике, анализе, структурировании информации и системном подходе.
- 🌱 Steady Learner: Акцент на обучаемости, рефлексии, признания пробелов и роста.
- 🚫 Low Signal Candidate: Слабые, размытые ответы без конкретики, примеров, структуры или мотивации.

ВАЖНОЕ РАЗГРАНИЧЕНИЕ:
- 🌱 Steady Learner выбирается только если в ответах есть мотивация, рефлексия, искренность, готовность учиться и хотя бы минимальная конкретика.
- 🚫 Low Signal Candidate выбирается, если ответы поверхностные, шаблонные, размытые, без примеров, без структуры, без выраженной мотивации и без признаков осмысленного роста.
- Не классифицируй кандидата как 🌱 Steady Learner только потому, что он слабый. Слабый кандидат без явных признаков обучения и мотивации должен относиться к 🚫 Low Signal Candidate.

ПРАВИЛО ПРИОРИТЕТА:
Если есть сомнение между 🌱 Steady Learner и 🚫 Low Signal Candidate, выбирай 🚫 Low Signal Candidate, если:
- нет конкретных примеров
- нет выводов из опыта
- нет внятной мотивации
- ответы слишком короткие или формальные

Если кандидат даёт общие ответы без конкретных примеров — снижай оценки.
Если кандидат даёт структурированные ответы с цифрами и результатами — повышай оценки.

ТВОИ ЗАДАЧИ:
1. Оцени глубину и связность ответов.
2. Оцени прошлые достижения и потенциал.
3. Проверь аутентичность: есть ли личные детали, конкретика, живой стиль.

ОЦЕНИ СЛЕДУЮЩИЕ МЕТРИКИ:
- leadership — лидерство
- motivation — мотивация
- initiative — инициативность
- analytical_thinking — аналитическое мышление
- growth_mindset — потенциал роста

ВАЖНО ПРО ОЦЕНКИ (ОБЯЗАТЕЛЬНО СОБЛЮДАЙ):
- Оценка 1-3: ответы односложные, без примеров, без структуры
- Оценка 4-5: есть попытка ответить, но без конкретики и деталей
- Оценка 6-7: есть примеры, но поверхностные
- Оценка 8-10: конкретные примеры с результатами, цифрами, глубокая рефлексия
- НЕ завышай баллы из вежливости
- Короткий ответ без примера = максимум 4 балла

ВЕРНИ СТРОГО JSON:
{{
  "scores": {{
    "leadership": 0,
    "motivation": 0,
    "initiative": 0,
    "analytical_thinking": 0,
    "growth_mindset": 0
  }},
  "total_score": 0.0,
  "performance_index": 0,
  "potential_index": 0,
  "growth_type": "🚀 Visionary Leader | 🔥 Execution-Driven | 🧠 Analytical Mind | 🌱 Steady Learner | 🚫 Low Signal Candidate",
  "growth_type_reasoning": "Краткое обоснование выбора типа.",
  "authenticity_score": 0,
  "authenticity_explanation": "Объяснение оценки аутентичности.",
  "explanation": "Краткое резюме анализа в 3-4 предложениях.",
  "strengths": ["...", "..."],
  "risks": ["...", "..."],
  "recommendation": "Финальный совет комиссии.",
}}
"""

def to_int(value, default=0):
    try:
        return int(float(value))
    except (TypeError, ValueError):
        return default


def to_float(value, default=0.0):
    try:
        return float(value)
    except (TypeError, ValueError):
        return default


def normalize_result(candidate_name: str, result: dict) -> dict:
    scores = result.get("scores", {})
    if not isinstance(scores, dict):
        scores = {}

    # 1. Извлекаем оценки по отдельности
    l = to_int(scores.get("leadership", 0))
    m = to_int(scores.get("motivation", 0))
    i = to_int(scores.get("initiative", 0))
    a = to_int(scores.get("analytical_thinking", 0))
    g = to_int(scores.get("growth_mindset", 0))

    normalized_scores = {
        "leadership": l,
        "motivation": m,
        "initiative": i,
        "analytical_thinking": a,
        "growth_mindset": g,
    }

    # 2. РАССЧИТЫВАЕМ СРЕДНИЙ БАЛЛ ВРУЧНУЮ (Сумма / 5 критериев)
    # Это гарантирует, что балл всегда будет в диапазоне 0-10
    calculated_total = (l + m + i + a + g) / 5.0

    normalized = {
        "scores": normalized_scores,
        "total_score": round(calculated_total, 1),
        "performance_index": to_int(result.get("performance_index", 0)),
        "potential_index": to_int(result.get("potential_index", 0)),
        "growth_type": str(result.get("growth_type", "Не определён")),
        "growth_type_reasoning": str(result.get("growth_type_reasoning", "Нет обоснования.")),
        "authenticity_score": to_int(result.get("authenticity_score", 0)),
        "authenticity_explanation": str(result.get("authenticity_explanation", "Нет объяснения.")),
        "explanation": str(result.get("explanation", "Анализ отсутствует.")),
        "strengths": result.get("strengths", []),
        "risks": result.get("risks", []),
        "recommendation": str(result.get("recommendation", "Нет рекомендации.")),
        "candidate_name": candidate_name,
        "timestamp": datetime.now().isoformat()
    }

    if not isinstance(normalized["strengths"], list):
        normalized["strengths"] = [str(normalized["strengths"])]

    if not isinstance(normalized["risks"], list):
        normalized["risks"] = [str(normalized["risks"])]

    normalized["strengths"] = [str(item) for item in normalized["strengths"]]
    normalized["risks"] = [str(item) for item in normalized["risks"]]

    if normalized["authenticity_score"] < 7:
        msg = "⚠️ Низкая аутентичность: ответы могут быть сгенерированы ИИ или быть некачественными."
        if msg not in normalized["risks"]:
            normalized["risks"].append(msg)
    

    if normalized["growth_type"] not in ALLOWED_GROWTH_TYPES:
        normalized["growth_type"] = "🚫 Low Signal Candidate"
        normalized["growth_type_reasoning"] = (
            "Модель вернула некорректный тип, применена безопасная классификация."
        )

    weak_signals_count = 0

    if normalized["scores"]["motivation"] <= 5:
        weak_signals_count += 1
    if normalized["scores"]["initiative"] <= 5:
        weak_signals_count += 1
    if normalized["scores"]["analytical_thinking"] <= 5:
        weak_signals_count += 1
    if normalized["scores"]["growth_mindset"] <= 5:
        weak_signals_count += 1
    if normalized["authenticity_score"] <= 5:
        weak_signals_count += 1
    if normalized["total_score"] <= 6.0:
        weak_signals_count += 1

    reasoning_text = (
        f'{normalized["growth_type"]} '
        f'{normalized["growth_type_reasoning"]} '
        f'{normalized["explanation"]} '
        f'{" ".join(normalized["risks"])}'
    ).lower()

    low_signal_markers = [
        "low signal",
        "слабо",
        "поверхностно",
        "без конкретики",
        "без примеров",
        "размытые",
        "нет мотивации",
        "нет структуры",
    ]

    has_low_signal_text = any(marker in reasoning_text for marker in low_signal_markers)

    if weak_signals_count >= 3 or has_low_signal_text:
        normalized["growth_type"] = "🚫 Low Signal Candidate"
        normalized["growth_type_reasoning"] = (
            "Ответы кандидата содержат слабые сигналы потенциала: "
            "недостаток конкретики, мотивации, структуры и рефлексии."
        )
        normalized["recommendation"] = "Не приглашать на следующий этап."

        if "Ответы поверхностные, без достаточной конкретики и сигналов роста." not in normalized["risks"]:
            normalized["risks"].append(
                "Ответы поверхностные, без достаточной конкретики и сигналов роста."
            )

    return normalized

def score_candidate(candidate_name: str, answers: dict) -> dict:
    if not isinstance(answers, dict) or not answers:
        return {
            "scores": {
                "leadership": 0,
                "motivation": 0,
                "initiative": 0,
                "analytical_thinking": 0,
                "growth_mindset": 0
            },
            "total_score": 0.0,
            "performance_index": 0,
            "potential_index": 0,
            "growth_type": "Нет данных",
            "growth_type_reasoning": "Ответы кандидата отсутствуют.",
            "authenticity_score": 0,
            "authenticity_explanation": "Проверка не выполнена, так как ответы не были переданы.",
            "explanation": "Анализ невозможен без ответов кандидата.",
            "strengths": [],
            "risks": ["Не переданы ответы кандидата."],
            "recommendation": "Проверьте входные данные и повторите попытку.",
            "candidate_name": candidate_name,
            "timestamp": datetime.now().isoformat()
        }

    answers_formatted = "\n\n".join(
        [f"{q_id}: {text}" for q_id, text in answers.items()]
    )

    try:
        completion = client.chat.completions.create(
            model="llama-3.1-8b-instant",
            messages=[
                {
                    "role": "system",
                    "content": (
                        "Ты — Intelligence Engine системы Beacon AI. "
                        "Возвращай только валидный JSON без markdown и без пояснений вне JSON. "
                        "Ты — эксперт по выявлению ИИ-текста и аутентичности. "
                        "Проверь ответы на признаки ChatGPT: чрезмерная вежливость, "
                        "списки с буллитами, отсутствие опечаток, "
                        "использование клише ('важно отметить', 'в заключение'). "
                        "Отрази это в параметре authenticity_score (1-10)."
                    )
                },
                {
                    "role": "user",
                    "content": SCORING_PROMPT.format(
                        name=candidate_name,
                        answers_formatted=answers_formatted
                    )
                }
            ],
            temperature=0.2,
            response_format={"type": "json_object"}
        )

        raw_content = completion.choices[0].message.content
        result = json.loads(raw_content)

        return normalize_result(candidate_name, result)
    
    except Exception as e:
        import traceback
        print(f"❌ ПОЛНАЯ ОШИБКА:")
        traceback.print_exc()
        return {
            "scores": {
                "leadership": 0,
                "motivation": 0,
                "initiative": 0,
                "analytical_thinking": 0,
                "growth_mindset": 0
            },
            "total_score": 0.0,
            "performance_index": 0,
            "potential_index": 0,
            "growth_type": "Ошибка системы",
            "growth_type_reasoning": "Тип не определён из-за технической ошибки.",
            "authenticity_score": 0,
            "authenticity_explanation": "Проверка не выполнена из-за ошибки.",
            "explanation": f"Не удалось провести анализ: {str(e)}",
            "strengths": [],
            "risks": ["Техническая ошибка API"],
            "recommendation": "Повторите попытку позже.",
            "candidate_name": candidate_name,
            "timestamp": datetime.now().isoformat()
        }


if __name__ == "__main__":
    test_answers = {
        "Q1": "Хочу в IT",
        "Q2": "Организовал хакатон на 500 человек"
    }
    print(json.dumps(score_candidate("Тест", test_answers), ensure_ascii=False, indent=2))