import sys
import os
from fastapi import FastAPI, HTTPException

# Добавляем путь, чтобы Python видел папку backend
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

# Импортируем основную функцию оценки из нашего движка
from backend.scoring_engine import score_candidate as ai_score_candidate

app = FastAPI(title="InVision U AI Admission API")

@app.get("/")
def root():
    return {"message": "AI Admission System работает на базе Claude 🚀"}

@app.post("/score")
def score_endpoint(data: dict):
    """
    Принимает JSON с именем и ответами.
    Пример тела запроса:
    {
        "name": "Иван Иванов",
        "answers": {"Вопрос 1": "Ответ 1", "Вопрос 2": "Ответ 2"}
    }
    """
    candidate_name = data.get("name", "Unknown Candidate")
    answers = data.get("answers")

    if not answers or not isinstance(answers, dict):
        raise HTTPException(status_code=400, detail="Необходимо предоставить словарь с ответами 'answers'")

    try:
        # Вызываем нашу мощную функцию с Claude/Mock
        report = ai_score_candidate(candidate_name, answers)
        return report
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Ошибка при анализе: {str(e)}")