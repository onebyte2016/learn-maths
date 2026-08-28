from rest_framework import serializers

from apps.quizzes.serializers import QuizAttemptSerializer


class TopicStatSerializer(serializers.Serializer):
    topic_id = serializers.IntegerField()
    topic_title = serializers.CharField()
    correct = serializers.IntegerField()
    total = serializers.IntegerField()
    accuracy = serializers.FloatField()


class DashboardSerializer(serializers.Serializer):
    total_attempts = serializers.IntegerField()
    average_percentage = serializers.FloatField()
    topic_breakdown = TopicStatSerializer(many=True)
    strengths = TopicStatSerializer(many=True)
    weak_areas = TopicStatSerializer(many=True)
    recent_attempts = QuizAttemptSerializer(many=True)
