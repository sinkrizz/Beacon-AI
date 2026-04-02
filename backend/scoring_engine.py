import os
import json
from groq import Groq
from datetime import datetime
from dotenv import load_dotenv

load_dotenv()
client = Groq(api_key=os.getenv("GROQ_API_KEY"))

SCORING_PROMPT = """
Ты — экспертная система Beacon AI для оценки абитуриентов inVision U. 
Проанализируй ответы кандидата {name}.

ДАННЫЕ ДЛЯ АНАЛИЗА:
{answers_formatted}

ИНСТРУКЦИЯ ПО КЛАССИФИКАЦИИ (ТОЛЬКО ДЛЯ ТЕБЯ):
Используй эти внутренние критерии для выбора growth_type, но НЕ выводи их в финальный текст:
- 🚀 High Growth: Акцент на стратегии, будущем и масштабировании (ответы Q1, Q3).
- 🔥 Execution: Акцент на процессах, дедлайнах и результатах «здесь и сейчас» (ответ Q2).
- 🧠 Analytical: Поиск логических ошибок, опора на данные и системный подход.
- 🌱 Early-stage: Рефлексия, признание пробелов и фокус на обучении (ответ Q5).

ТВОИ ЗАДАЧИ (Intelligence Layer):
1. COGNITIVE DEPTH: Оцени глубину и логическую связность повествования (Coherence).
2. PERFORMANCE vs POTENTIAL: 
   - Performance: Оцени реальные прошлые достижения (ответы на Q2, Q4).
   - Potential: Оцени масштаб целей и реакцию на неудачи (ответы на Q3, Q5).
3. AUTHENTICITY CHECK: Проверь, не выглядят ли ответы как сгенерированные другим ИИ (слишком формальный стиль, отсутствие личных деталей).

ВЕРНИ ОТВЕТ СТРОГО В JSON:
{{
  "scores": {{
    "leadership": int, 
    "motivation": int,
    "growth_mindset": int,
    "clarity": int,
    "cognitive_depth": int
  }},
  "total_score": float,
  "performance_index": int,
  "potential_index": int,
  "growth_type": "🚀 Visionary Leader | 🔥 Execution-driven | 🧠 Analytical Mind | 🌱 Steady Learner",
  "authenticity_score": int,
  "explanation": "Глубокое резюме анализа логики и потенциала (3-4 предложения).",
  "strengths": ["...", "..."],
  "risks": ["..."],
  "recommendation": "Финальный совет комиссии.",
  "hidden_talent_flag": boolean
}}

ВЕРНИ СТРОГИЙ JSON:
{{
  ... (ваши баллы) ...
  "growth_type": "...",
  "growth_type_reasoning": "Краткое обоснование типа: укажи, какие именно фразы или идеи кандидата подтверждают этот выбор.",
  "authenticity_explanation": "Почему ты считаешь текст оригинальным или сгенерированным? Укажи на наличие личных деталей или, наоборот, на шаблонность.",
  ...
}}
"""

def score_candidate(candidate_name: str, answers: dict) -> dict:
    # Форматируем ответы
    answers_formatted = "\n\n".join([f"{q_id}: {text}" for q_id, text in answers.items()])

    try:
        completion = client.chat.completions.create(
            model="llama-3.1-8b-instant",
            messages=[
                {"role": "system", "content": "Ты — Intelligence Engine системы Beacon AI. Твой анализ точен, беспристрастен и возвращается только в JSON."},
                {"role": "user", "content": SCORING_PROMPT.format(name=candidate_name, answers_formatted=answers_formatted)}
            ],
            temperature=0.2, # Чуть выше для лучшего анализа текстов, но сохраняем структуру
            response_format={"type": "json_object"}
        )

        result = json.loads(completion.choices[0].message.content)

        if result.get("authenticity_score", 10) < 6:
            result["risks"].append("⚠️ Низкая аутентичность: ответы напоминают шаблонную генерацию ИИ.")

        # Метаданные для фронтенда
        result["candidate_name"] = candidate_name
        result["timestamp"] = datetime.now().isoformat()
        
        return result

    except Exception as e:
        print(f"❌ Error in Scoring Engine: {e}")
        return {
            "total_score": 0,
            "growth_type": "Ошибка системы",
            "explanation": f"Не удалось провести анализ: {str(e)}",
            "scores": {"leadership": 0, "motivation": 0, "growth_mindset": 0, "clarity": 0, "cognitive_depth": 0},
            "strengths": [], "risks": ["Техническая ошибка API"], "recommendation": "Повторите попытку позже."
        }

if __name__ == "__main__":
    # Тест
    test_answers = {"Q1": "Хочу в IT", "Q2": "Сделал сайт на коленке за ночь."}
    print(score_candidate("Тест", test_answers))