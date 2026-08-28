from django.contrib import admin

from .models import AnswerSubmission, Choice, Question, Quiz, QuizAttempt


class ChoiceInline(admin.TabularInline):
    model = Choice
    extra = 4


class QuestionInline(admin.TabularInline):
    model = Question
    extra = 1
    show_change_link = True


@admin.register(Quiz)
class QuizAdmin(admin.ModelAdmin):
    list_display = ("title", "quiz_type", "topic", "class_level", "exam_board", "exam_year", "is_published", "question_count")
    list_filter = ("quiz_type", "exam_board", "class_level", "is_published")
    search_fields = ("title",)
    inlines = [QuestionInline]


@admin.register(Question)
class QuestionAdmin(admin.ModelAdmin):
    list_display = ("__str__", "quiz", "topic", "order")
    list_filter = ("quiz", "topic")
    inlines = [ChoiceInline]


@admin.register(QuizAttempt)
class QuizAttemptAdmin(admin.ModelAdmin):
    list_display = ("student", "quiz", "score", "total_questions", "started_at", "submitted_at")
    list_filter = ("quiz",)
    search_fields = ("student__email",)
    readonly_fields = ("started_at",)


@admin.register(AnswerSubmission)
class AnswerSubmissionAdmin(admin.ModelAdmin):
    list_display = ("attempt", "question", "selected_choice", "is_correct")
    list_filter = ("is_correct",)
