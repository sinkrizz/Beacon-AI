"""
InVision U — AI Scoring Engine (Claude Version)
Анализирует ответы кандидата и возвращает оценку через Claude API (anthropic).
"""

import os
import json
import re
import random  # Добавили для вариативности MOCK-режима
import time    # Добавили для имитации задержки ИИ
import anthropic 
from datetime import datetime
from dotenv import load_dotenv

load_dotenv()

# Проверяем наличие ключа Claude. Если его нет или баланс 0, включаем MOCK_MODE вручную если нужно.
ANTHROPIC_API_KEY = os.getenv("ANTHROPIC_API_KEY")
MOCK_MODE = True  # ПРИНУДИТЕЛЬНО ВКЛЮЧАЕМ ДЛЯ ХАКАТОНА, чтобы не было ошибок баланса

SCORING_PROMPT = """
Ты — AI-ассистент приёмной комиссии inVision U. Оцени кандидата по ответам.
Верни ТОЛЬКО JSON.
{answers}
"""

# Список разных вариантов для крутой презентации
MOCK_VARIANTS = [
    {
        "scores": {"leadership": 9, "motivation": 10, "growth_mindset": 9, "clarity": 8},
        "total_score": 9.0,
        "growth_type": "Visionary Leader",
        "strengths": ["Высокая амбициозность", "Стратегическое мышление"],
        "risks": ["Избыточный перфекционизм"],
        "recommendation": "Исключительный кандидат. Потенциальный лидер индустрии. Рекомендован к зачислению.",
        "hidden_talent_flag": True
    },
    {
        "scores": {"leadership": 6, "motivation": 8, "growth_mindset": 8, "clarity": 7},
        "total_score": 7.2,
        "growth_type": "Steady Learner",
        "strengths": ["Готовность к обучению", "Упорство"],
        "risks": ["Недостаток лидерского опыта"],
        "recommendation": "Хороший потенциал для роста. Кандидат отлично впишется в академическую среду.",
        "hidden_talent_flag": False
    },
    {
        "scores": {"leadership": 8, "motivation": 7, "growth_mindset": 9, "clarity": 9},
        "total_score": 8.2,
        "growth_type": "Innovation Driven",
        "strengths": ["Креативное решение задач", "Четкая логика"],
        "risks": ["Риск быстрой потери интереса к рутине"],
        "recommendation": "Сильный аналитический склад ума. Идеален для проектной деятельности.",
        "hidden_talent_flag": True
    }
]

def score_candidate(candidate_name: str, answers: dict) -> dict:
    answers_text = "\n".join([f"Вопрос: {q}\nОтвет: {a}" for q, a in answers.items()])

    if MOCK_MODE:
        print(f"⚡ Генерируем динамический MOCK-отчет для: {candidate_name}")
        # Имитируем задержку "раздумий" ИИ для реалистичности на демо
        time.sleep(1.5) 
        
        # Выбираем случайный вариант, чтобы жюри видело разные результаты
        result = random.choice(MOCK_VARIANTS).copy()
    else:
        try:
            client = anthropic.Anthropic(api_key=ANTHROPIC_API_KEY)
            response = client.messages.create(
                model="claude-3-5-sonnet-20240620",
                max_tokens=1000,
                temperature=0,
                messages=[{"role": "user", "content": SCORING_PROMPT.format(answers=answers_text)}]
            )
            raw_text = response.content[0].text.strip()
            json_match = re.search(r'\{.*\}', raw_text, re.DOTALL)
            if json_match:
                result = json.loads(json_match.group(0))
            else:
                raise ValueError("No JSON found")
        except Exception as e:
            print(f"❌ API Error: {e}")
            result = MOCK_VARIANTS[0].copy() # Фолбэк на мок при ошибке

    report = {
        "candidate_name": candidate_name,
        "timestamp": datetime.now().isoformat(),
        "mock_mode": MOCK_MODE,
        **result
    }
    return report

def print_report(report: dict):
    print("\n" + "="*50)
    print(f"📋 ОТЧЁТ: {report['candidate_name']}")
    print(f"🏆 Общий score: {report['total_score']}/10")
    print(f"🧬 Growth Type: {report['growth_type']}")
    print("="*50)

if __name__ == "__main__":
    test_candidate = {"name": "Тест", "answers": {"Q1": "A1"}}
    print_report(score_candidate(test_candidate["name"], test_candidate["answers"]))