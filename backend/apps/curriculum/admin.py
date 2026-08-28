from django.contrib import admin

from .models import ClassLevel, Term, Topic


class TermInline(admin.TabularInline):
    model = Term
    extra = 1


class TopicInline(admin.TabularInline):
    model = Topic
    extra = 1
    fields = ("title", "order", "is_published")


@admin.register(ClassLevel)
class ClassLevelAdmin(admin.ModelAdmin):
    list_display = ("name", "order", "student_count")
    ordering = ("order",)
    inlines = [TermInline]
    prepopulated_fields = {"slug": ("name",)}

    @admin.display(description="Students")
    def student_count(self, obj):
        return obj.students.count()


@admin.register(Term)
class TermAdmin(admin.ModelAdmin):
    list_display = ("name", "class_level", "order", "topic_count")
    list_filter = ("class_level",)
    inlines = [TopicInline]

    @admin.display(description="Topics")
    def topic_count(self, obj):
        return obj.topics.count()


@admin.register(Topic)
class TopicAdmin(admin.ModelAdmin):
    list_display = ("title", "term", "order", "is_published", "lesson_count")
    list_filter = ("term__class_level", "term", "is_published")
    search_fields = ("title",)
    prepopulated_fields = {"slug": ("title",)}

    @admin.display(description="Lessons")
    def lesson_count(self, obj):
        return obj.lessons.count()
