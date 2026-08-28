from django.db import models
from django.utils import timezone


class Quiz(models.Model):
    class QuizType(models.TextChoices):
        TOPIC_QUIZ = "topic_quiz", "Topic Quiz"
        MOCK_EXAM = "mock_exam", "Mock Exam"

    class ExamBoard(models.TextChoices):
        WAEC = "waec", "WAEC"
        NECO = "neco", "NECO"
        JAMB = "jamb", "JAMB"
        NONE = "", "N/A"

    title = models.CharField(max_length=200)
    quiz_type = models.CharField(max_length=15, choices=QuizType.choices, default=QuizType.TOPIC_QUIZ)

    # Topic quizzes belong to exactly one topic (short quiz after watching a lesson).
    topic = models.ForeignKey(
        "curriculum.Topic", null=True, blank=True, on_delete=models.CASCADE, related_name="quizzes"
    )
    # Mock exams span a whole class level / exam board instead of a single topic;
    # individual Questions still carry their own topic so results can be scored
    # by topic on the performance dashboard.
    class_level = models.ForeignKey(
        "curriculum.ClassLevel", null=True, blank=True, on_delete=models.CASCADE, related_name="mock_exams"
    )
    exam_board = models.CharField(max_length=6, choices=ExamBoard.choices, blank=True)
    exam_year = models.PositiveIntegerField(null=True, blank=True)

    time_limit_minutes = models.PositiveIntegerField(
        default=0, help_text="0 = untimed (typical for a topic quiz). Mock exams are usually timed."
    )
    is_published = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.title

    @property
    def question_count(self):
        return self.questions.count()


class Question(models.Model):
    quiz = models.ForeignKey(Quiz, on_delete=models.CASCADE, related_name="questions")
    # Denormalized topic reference so mock-exam questions (pulled from many
    # topics) can still be scored per-topic even though the Quiz itself spans
    # a whole class level/exam.
    topic = models.ForeignKey(
        "curriculum.Topic", null=True, blank=True, on_delete=models.SET_NULL, related_name="questions"
    )
    text = models.TextField()
    image = models.ImageField(upload_to="question_images/%Y/%m/", null=True, blank=True)
    explanation = models.TextField(
        blank=True, help_text="Shown after grading, explains the correct answer."
    )
    order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ["order", "id"]

    def __str__(self):
        return self.text[:80]


class Choice(models.Model):
    question = models.ForeignKey(Question, on_delete=models.CASCADE, related_name="choices")
    text = models.CharField(max_length=500)
    is_correct = models.BooleanField(default=False)
    order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ["order", "id"]

    def __str__(self):
        return self.text[:80]


class QuizAttempt(models.Model):
    student = models.ForeignKey("accounts.User", on_delete=models.CASCADE, related_name="quiz_attempts")
    quiz = models.ForeignKey(Quiz, on_delete=models.CASCADE, related_name="attempts")
    started_at = models.DateTimeField(default=timezone.now)
    submitted_at = models.DateTimeField(null=True, blank=True)
    score = models.PositiveIntegerField(default=0)
    total_questions = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ["-started_at"]

    def __str__(self):
        return f"{self.student.email} - {self.quiz.title} ({self.score}/{self.total_questions})"

    @property
    def is_submitted(self):
        return self.submitted_at is not None

    @property
    def percentage(self):
        if not self.total_questions:
            return 0
        return round((self.score / self.total_questions) * 100, 1)

    @property
    def is_expired(self):
        if not self.quiz.time_limit_minutes or self.is_submitted:
            return False
        deadline = self.started_at + timezone.timedelta(minutes=self.quiz.time_limit_minutes)
        return timezone.now() > deadline


class AnswerSubmission(models.Model):
    attempt = models.ForeignKey(QuizAttempt, on_delete=models.CASCADE, related_name="answers")
    question = models.ForeignKey(Question, on_delete=models.CASCADE, related_name="submissions")
    selected_choice = models.ForeignKey(
        Choice, null=True, blank=True, on_delete=models.SET_NULL, related_name="submissions"
    )
    is_correct = models.BooleanField(default=False)
    answered_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ("attempt", "question")

    def __str__(self):
        return f"{self.attempt} - Q{self.question_id}"
