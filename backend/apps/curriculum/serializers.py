from rest_framework import serializers

from .models import ClassLevel, Term, Topic


class TopicSerializer(serializers.ModelSerializer):
    lesson_count = serializers.IntegerField(source="lessons.count", read_only=True)
    quiz_count = serializers.IntegerField(source="quizzes.count", read_only=True)

    class Meta:
        model = Topic
        fields = ["id", "title", "slug", "summary", "order", "is_published", "lesson_count", "quiz_count"]


class TermSerializer(serializers.ModelSerializer):
    topics = TopicSerializer(many=True, read_only=True)

    class Meta:
        model = Term
        fields = ["id", "name", "order", "topics"]


class ClassLevelSerializer(serializers.ModelSerializer):
    class Meta:
        model = ClassLevel
        fields = ["id", "name", "slug", "order", "description"]


class ClassLevelDetailSerializer(serializers.ModelSerializer):
    terms = TermSerializer(many=True, read_only=True)

    class Meta:
        model = ClassLevel
        fields = ["id", "name", "slug", "order", "description", "terms"]
