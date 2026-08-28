"""Auto-grading logic for topic quizzes and timed mock exams."""

from django.utils import timezone

from .models import AnswerSubmission, Choice, Quiz, QuizAttempt


def start_attempt(student, quiz: Quiz) -> QuizAttempt:
    return QuizAttempt.objects.create(
        student=student, quiz=quiz, total_questions=quiz.questions.count()
    )


def record_answer(attempt: QuizAttempt, question_id: int, choice_id: int | None) -> AnswerSubmission:
    if attempt.is_submitted:
        raise ValueError("This attempt has already been submitted.")
    if attempt.is_expired:
        raise ValueError("Time is up for this mock exam attempt.")

    choice = None
    is_correct = False
    if choice_id is not None:
        choice = Choice.objects.get(id=choice_id, question_id=question_id)
        is_correct = choice.is_correct

    answer, _ = AnswerSubmission.objects.update_or_create(
        attempt=attempt,
        question_id=question_id,
        defaults={"selected_choice": choice, "is_correct": is_correct},
    )
    return answer


def finalize_attempt(attempt: QuizAttempt) -> QuizAttempt:
    if attempt.is_submitted:
        return attempt
    score = attempt.answers.filter(is_correct=True).count()
    attempt.score = score
    attempt.total_questions = attempt.quiz.questions.count()
    attempt.submitted_at = timezone.now()
    attempt.save(update_fields=["score", "total_questions", "submitted_at"])
    return attempt
