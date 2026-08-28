from rest_framework import serializers

from .models import LiveClass


class LiveClassSerializer(serializers.ModelSerializer):
    class Meta:
        model = LiveClass
        fields = [
            "id", "title", "description", "class_level", "topic",
            "scheduled_start", "scheduled_end", "status", "recording_url",
        ]


class JoinInfoSerializer(serializers.Serializer):
    domain = serializers.CharField()
    room_name = serializers.CharField()
    jwt = serializers.CharField(allow_null=True)
    display_name = serializers.CharField()
