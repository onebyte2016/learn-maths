from django.contrib.auth.password_validation import validate_password
from rest_framework import serializers
from rest_framework_simplejwt.serializers import TokenObtainPairSerializer

from .models import ParentChildLink, User


class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = [
            "id", "email", "first_name", "last_name", "role", "phone_number",
            "class_level", "exam_goal", "exam_goal_year", "created_at",
        ]
        read_only_fields = ["id", "role", "created_at"]


class RegisterSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True, validators=[validate_password])
    role = serializers.ChoiceField(choices=[User.Role.STUDENT, User.Role.PARENT], default=User.Role.STUDENT)

    class Meta:
        model = User
        fields = [
            "id", "email", "password", "first_name", "last_name", "role",
            "phone_number", "class_level", "exam_goal", "exam_goal_year",
        ]

    def create(self, validated_data):
        password = validated_data.pop("password")
        user = User(**validated_data)
        user.set_password(password)
        user.save()
        return user


class EmailTokenObtainPairSerializer(TokenObtainPairSerializer):
    """Adds a bit of user context to the JWT login response."""

    def validate(self, attrs):
        data = super().validate(attrs)
        data["user"] = UserSerializer(self.user).data
        return data


class ParentChildLinkSerializer(serializers.ModelSerializer):
    student_email = serializers.EmailField(write_only=True)
    student = UserSerializer(read_only=True)

    class Meta:
        model = ParentChildLink
        fields = ["id", "student", "student_email", "created_at"]
        read_only_fields = ["id", "created_at"]

    def validate_student_email(self, value):
        try:
            student = User.objects.get(email=value, role=User.Role.STUDENT)
        except User.DoesNotExist:
            raise serializers.ValidationError("No student account found with that email.")
        self._student = student
        return value

    def create(self, validated_data):
        validated_data.pop("student_email")
        parent = self.context["request"].user
        link, _ = ParentChildLink.objects.get_or_create(parent=parent, student=self._student)
        return link
