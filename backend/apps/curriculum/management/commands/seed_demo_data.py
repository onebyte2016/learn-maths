from datetime import timedelta

from django.core.management.base import BaseCommand
from django.utils import timezone

from apps.curriculum.models import ClassLevel, Term, Topic
from apps.liveclasses.models import LiveClass
from apps.quizzes.models import Choice, Question, Quiz
from apps.subscriptions.models import Plan
from apps.videos.models import Lesson


class Command(BaseCommand):
    help = "Seeds demo curriculum, quiz, subscription plan, and live class data for local development."

    def handle(self, *args, **options):
        self.stdout.write("Seeding demo data...")

        class_levels = {}
        for i, name in enumerate(["SS1", "SS2", "SS3", "JAMB Prep"]):
            cl, _ = ClassLevel.objects.get_or_create(name=name, defaults={"order": i})
            class_levels[name] = cl

        ss2 = class_levels["SS2"]
        term, _ = Term.objects.get_or_create(class_level=ss2, name="First Term", defaults={"order": 0})

        topics_data = [
            ("Quadratic Equations", "Solving quadratics by factorization, completing the square, and formula."),
            ("Indices", "Laws of indices and simplifying expressions with powers."),
            ("Logarithms", "Introduction to logarithms and their laws."),
        ]

        for order, (title, summary) in enumerate(topics_data):
            topic, _ = Topic.objects.get_or_create(
                term=term, title=title,
                defaults={"summary": summary, "order": order, "is_published": True},
            )

            lesson, _ = Lesson.objects.get_or_create(
                topic=topic, title=f"{title} - Introduction",
                defaults={
                    "description": f"An introductory lesson on {title.lower()}.",
                    "duration_seconds": 900,
                    "order": 0,
                    "is_published": True,
                    # Placeholder UID -- replace with a real Cloudflare Stream
                    # video UID once lesson videos are uploaded via the admin.
                    "cloudflare_video_uid": "",
                },
            )

            quiz, created = Quiz.objects.get_or_create(
                topic=topic, title=f"{title} - Topic Quiz",
                defaults={"quiz_type": Quiz.QuizType.TOPIC_QUIZ, "is_published": True},
            )
            if created:
                q1 = Question.objects.create(
                    quiz=quiz, topic=topic, order=0,
                    text=f"Which of these best describes {title.lower()}?",
                )
                Choice.objects.create(question=q1, text="A core WAEC/JAMB math topic", is_correct=True, order=0)
                Choice.objects.create(question=q1, text="Not part of the syllabus", is_correct=False, order=1)
                Choice.objects.create(question=q1, text="Only relevant to physics", is_correct=False, order=2)
                Choice.objects.create(question=q1, text="An English literature term", is_correct=False, order=3)

        # A JAMB mock exam with a couple of sample questions spanning topics.
        mock, created = Quiz.objects.get_or_create(
            title="JAMB 2027 Mathematics Mock Exam 1",
            quiz_type=Quiz.QuizType.MOCK_EXAM,
            defaults={
                "class_level": class_levels["JAMB Prep"],
                "exam_board": Quiz.ExamBoard.JAMB,
                "exam_year": 2027,
                "time_limit_minutes": 40,
                "is_published": True,
            },
        )
        if created:
            quad_topic = Topic.objects.get(term=term, title="Quadratic Equations")
            q = Question.objects.create(
                quiz=mock, topic=quad_topic, order=0,
                text="Solve: x^2 - 5x + 6 = 0",
            )
            Choice.objects.create(question=q, text="x = 2 or x = 3", is_correct=True, order=0)
            Choice.objects.create(question=q, text="x = -2 or x = -3", is_correct=False, order=1)
            Choice.objects.create(question=q, text="x = 1 or x = 6", is_correct=False, order=2)
            Choice.objects.create(question=q, text="No real roots", is_correct=False, order=3)

        Plan.objects.get_or_create(
            name="Monthly - All Access",
            defaults={"price_naira": 3000, "duration_days": 30, "description": "Full access to all class levels."},
        )
        Plan.objects.get_or_create(
            name="Monthly - SS2 Math",
            class_level=ss2,
            defaults={"price_naira": 2000, "duration_days": 30, "description": "SS2 lessons, quizzes and live classes."},
        )

        start = timezone.now() + timedelta(days=2)
        LiveClass.objects.get_or_create(
            title="SS2 Live Class: Quadratic Equations Q&A",
            defaults={
                "description": "Live walkthrough + Q&A on solving quadratic equations.",
                "class_level": ss2,
                "topic": Topic.objects.get(term=term, title="Quadratic Equations"),
                "scheduled_start": start,
                "scheduled_end": start + timedelta(hours=1),
                "status": LiveClass.Status.SCHEDULED,
            },
        )

        self.stdout.write(self.style.SUCCESS("Demo data seeded successfully."))
