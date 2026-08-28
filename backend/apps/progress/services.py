"""Aggregates quiz results into the 'strengths & weak areas' performance dashboard."""

from django.db.models import Count, Q

from apps.quizzes.models import AnswerSubmission, QuizAttempt


def build_dashboard(student) -> dict:
    attempts = QuizAttempt.objects.filter(student=student, submitted_at__isnull=False)
    total_attempts = attempts.count()
    if total_attempts:
        avg_pct = sum(a.percentage for a in attempts) / total_attempts
    else:
        avg_pct = 0

    # Per-topic breakdown: every answered question is tagged with a topic
    # (directly, or via the question's own topic for mock-exam questions),
    # so we can show exactly which topics a student is weak in.
    topic_stats = (
        AnswerSubmission.objects.filter(attempt__student=student, attempt__submitted_at__isnull=False)
        .exclude(question__topic__isnull=True)
        .values("question__topic_id", "question__topic__title")
        .annotate(
            total=Count("id"),
            correct=Count("id", filter=Q(is_correct=True)),
        )
        .order_by("question__topic__title")
    )

    topic_breakdown = []
    for row in topic_stats:
        total = row["total"]
        correct = row["correct"]
        accuracy = round((correct / total) * 100, 1) if total else 0
        topic_breakdown.append({
            "topic_id": row["question__topic_id"],
            "topic_title": row["question__topic__title"],
            "correct": correct,
            "total": total,
            "accuracy": accuracy,
        })

    strengths = sorted([t for t in topic_breakdown if t["accuracy"] >= 70], key=lambda t: -t["accuracy"])
    weak_areas = sorted([t for t in topic_breakdown if t["accuracy"] < 50], key=lambda t: t["accuracy"])

    recent_attempts = attempts.select_related("quiz").order_by("-submitted_at")[:10]

    return {
        "total_attempts": total_attempts,
        "average_percentage": round(avg_pct, 1),
        "topic_breakdown": topic_breakdown,
        "strengths": strengths[:5],
        "weak_areas": weak_areas[:5],
        "recent_attempts": recent_attempts,
    }
