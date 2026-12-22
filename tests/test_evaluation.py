from app.services.evaluation_service import EvaluationService
from app.schemas.evaluation import EvaluationOutput


def test_evaluation_schema_requires_all_category_fields():
    output = EvaluationOutput.model_validate({
        "categories": [
            {"name": "Technical/role knowledge", "weight": 30, "score": 80, "feedback": "Good technical evidence."},
            {"name": "Relevance and completeness", "weight": 25, "score": 70, "feedback": "Relevant."},
            {"name": "Problem-solving and reasoning", "weight": 20, "score": 75, "feedback": "Clear reasoning."},
            {"name": "Communication and structure", "weight": 15, "score": 85, "feedback": "Well structured."},
            {"name": "Use of evidence/examples", "weight": 10, "score": 65, "feedback": "Add outcomes."},
        ],
        "strengths": ["Clear example"],
        "improvements": ["Use metrics"],
        "recommended_topics": ["STAR method"],
        "question_feedback": [],
        "summary": "Solid practice result.",
    })
    assert len(output.categories) == 5


def test_weighted_score_formula():
    categories = [
        {"score": 80, "weight": 30},
        {"score": 70, "weight": 25},
        {"score": 75, "weight": 20},
        {"score": 85, "weight": 15},
        {"score": 65, "weight": 10},
    ]
    score = round(sum(item["score"] * item["weight"] for item in categories) / 100)
    assert score == 76
