from django.db import models
from django.contrib.auth.models import User
from django.utils import timezone


# ---------------- SCHOOL ----------------

class School(models.Model):
    PLAN_CHOICES = (
        ("STARTER", "Starter"),
        ("PRO", "Professional"),
        ("ENTERPRISE", "Enterprise"),
    )

    admin = models.OneToOneField(
        User,
        on_delete=models.CASCADE,
        related_name="school"
    )
    name = models.CharField(max_length=200)
    board = models.CharField(max_length=50, default="CBSE")
    email = models.EmailField(unique=True)
    address = models.TextField(default="Not Provided")

    plan = models.CharField(
        max_length=20,
        choices=PLAN_CHOICES,
        default="STARTER"
    )

    def __str__(self):
        return self.name


# ---------------- CLASS ----------------

class ClassRoom(models.Model):
    school = models.ForeignKey(
        School,
        on_delete=models.CASCADE,
        related_name="classes"
    )
    name = models.CharField(max_length=50)
    max_students = models.PositiveIntegerField(default=30)

    def student_count(self):
        return self.students.count()

    def is_full(self):
        return self.student_count() >= self.max_students

    def __str__(self):
        return f"{self.name} - {self.school.name}"


# ---------------- STUDENT ----------------

class Student(models.Model):
    user = models.OneToOneField(
        User,
        on_delete=models.CASCADE
    )
    school = models.ForeignKey(
        School,
        on_delete=models.CASCADE,
        related_name="students"
    )
    school_class = models.ForeignKey(
        ClassRoom,
        on_delete=models.PROTECT,
        related_name="students"
    )
    roll_no = models.CharField(max_length=30)
    parent_phone = models.CharField(max_length=20)

    def __str__(self):
        return self.user.username


# ---------------- NOTES ----------------

class Note(models.Model):
    title = models.CharField(max_length=200)
    file = models.FileField(upload_to="notes/")
    classroom = models.ForeignKey(
        ClassRoom,
        on_delete=models.CASCADE,
        related_name="notes"
    )
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.title


# ---------------- TEST ----------------

class Test(models.Model):
    title = models.CharField(max_length=200)
    classroom = models.ForeignKey(
        ClassRoom,
        on_delete=models.CASCADE,
        related_name="tests"
    )
    date = models.DateField(default=timezone.now)

    def __str__(self):
        return self.title


# ---------------- QUESTION ----------------
class Question(models.Model):
    QUESTION_TYPE = (
        ("MCQ", "MCQ"),
        ("SUB", "Subjective"),
    )

    test = models.ForeignKey(Test, on_delete=models.CASCADE)
    question = models.TextField()
    option_a = models.CharField(max_length=200, blank=True)
    option_b = models.CharField(max_length=200, blank=True)
    option_c = models.CharField(max_length=200, blank=True)
    option_d = models.CharField(max_length=200, blank=True)
    correct_answer = models.CharField(max_length=1, blank=True)
    question_type = models.CharField(max_length=3, choices=QUESTION_TYPE)
# ---------------- RESULT ----------------

class Result(models.Model):
    student = models.ForeignKey(
        Student,
        on_delete=models.CASCADE,
        related_name="results"
    )
    test = models.ForeignKey(
        Test,
        on_delete=models.CASCADE,
        related_name="results"
    )
    score = models.IntegerField()

    class Meta:
        unique_together = ("student", "test")

    def __str__(self):
        return f"{self.student} - {self.test}"
    


class Contact(models.Model):
    name = models.CharField(max_length=100)
    email = models.EmailField()
    subject = models.CharField(max_length=200)
    message = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.name} - {self.subject}"