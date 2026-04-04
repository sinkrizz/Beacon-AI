from fastapi import FastAPI, HTTPException
from backend.scoring_engine import score_candidate

app = FastAPI(title="InVision U AI Admission API")


@app.get("/")
def root():
    return {"message": "AI Admission System работает на базе Groq + Llama 🚀"}


@app.post("/score")
def score_endpoint(data: dict):
    candidate_name = data.get("name", "Unknown Candidate")
    answers = data.get("answers")

    if not answers or not isinstance(answers, dict):
        raise HTTPException(
            status_code=400,
            detail="Необходимо предоставить словарь с ответами 'answers'"
        )

    try:
        report = score_candidate(candidate_name, answers)
        return report
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Ошибка при анализе: {str(e)}")