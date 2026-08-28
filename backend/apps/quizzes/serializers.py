from rest_framework import serializers

from .models import AnswerSubmission, Choice, Question, Quiz, QuizAttempt


class ChoiceSerializer(serializers.ModelSerializer):
    """What the student sees while taking the quiz -- no `is_correct` leak."""

    class Meta:
        model = Choice
        fields = ["id", "text", "order"]


class ChoiceResultSerializer(serializers.ModelSerializer):
    """Shown after grading, in review."""

    class Meta:
        model = Choice
        fields = ["id", "text", "order", "is_correct"]


class QuestionSerializer(serializers.ModelSerializer):
    choices = ChoiceSerializer(many=True, read_only=True)

    class Meta:
        model = Question
        fields = ["id", "topic", "text", "image", "order", "choices"]


class QuizListSerializer(serializers.ModelSerializer):
    question_count = serializers.IntegerField(read_only=True)

    class Meta:
        model = Quiz
        fields = [
            "id", "title", "quiz_type", "topic", "class_level",
            "exam_board", "exam_year", "time_limit_minutes", "question_count",
        ]


class QuizDetailSerializer(serializers.ModelSerializer):
    questions = QuestionSerializer(many=True, read_only=True)

    class Meta:
        model = Quiz
        fields = [
            "id", "title", "quiz_type", "topic", "class_level",
            "exam_board", "exam_year", "time_limit_minutes", "questions",
        ]


class QuizAttemptSerializer(serializers.ModelSerializer):
    percentage = serializers.FloatField(read_only=True)
    is_submitted = serializers.BooleanField(read_only=True)
    is_expired = serializers.BooleanField(read_only=True)
    quiz = QuizListSerializer(read_only=True)

    class Meta:
        model = QuizAttempt
        fields = [
            "id", "quiz", "started_at", "submitted_at", "score",
            "total_questions", "percentage", "is_submitted", "is_expired",
        ]


class SubmitAnswerSerializer(serializers.Serializer):
    question_id = serializers.IntegerField()
    choice_id = serializers.IntegerField(allow_null=True)


class AnswerResultSerializer(serializers.ModelSerializer):
    question = QuestionSerializer(read_only=True)
    correct_choice = serializers.SerializerMethodField()

    class Meta:
        model = AnswerSubmission
        fields = ["id", "question", "selected_choice", "is_correct", "correct_choice"]

    def get_correct_choice(self, obj):
        correct = obj.question.choices.filter(is_correct=True).first()
        return ChoiceResultSerializer(correct).data if correct else None


class AttemptResultSerializer(QuizAttemptSerializer):
    answers = AnswerResultSerializer(many=True, read_only=True)

    class Meta(QuizAttemptSerializer.Meta):
        fields = QuizAttemptSerializer.Meta.fields + ["answers"]
