from django.http import HttpResponseForbidden
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.contrib.auth.models import User

from .models import (
    Contact, School, ClassRoom, Student,
    Note, Test, Question, Result
)


def home(request):
    return render(request, "dashboard.html")
# ---------------- AUTH ----------------

def register(request):
    if request.method == "POST":
        school_name = request.POST.get("school_name")
        email = request.POST.get("email")
        password = request.POST.get("password")

        if User.objects.filter(username=email).exists():
            messages.error(request, "Email already registered")
            return redirect("register")

        user = User.objects.create_user(
            username=email,
            email=email,
            password=password
        )

        School.objects.create(
            admin=user,
            name=school_name,
            email=email
        )

        messages.success(request, "School registered successfully")
        return redirect("login")

    return render(request, "register.html")


def login_view(request):
    if request.method == "POST":
        user = authenticate(
            username=request.POST["username"],
            password=request.POST["password"]
        )
        if user:
            login(request, user)
            return redirect("dashboard")

        messages.error(request, "Invalid login")

    return render(request, "login.html")


def logout_view(request):
    logout(request)
    return redirect("login")

def contact_page(request):
    if request.method == "POST":
        Contact.objects.create(
            name=request.POST.get("name"),
            email=request.POST.get("email"),
            subject=request.POST.get("subject"),
            message=request.POST.get("message"),
        )
        messages.success(request, "Your message has been sent successfully!")
        return redirect("contact")

    return render(request, "contact.html")



def feature_page(request):
    return render(request, "features.html")

@login_required
def pricing_page(request):
    school = request.user.school

    if request.method == "POST":
        plan = request.POST.get("plan")
        school.plan = plan
        school.save()
        messages.success(request, "Plan updated successfully!")
        return redirect("dashboard")

    return render(request, "pricing.html", {"school": school})
# ---------------- DASHBOARD ----------------

@login_required
def dashboard(request):
    school = request.user.school
    total_students = Student.objects.filter(school=school).count()
    classes = ClassRoom.objects.filter(school=school).count()

    return render(request, "schoolpage.html", {
        "school": school,
        "total_students": total_students,
        "classes": classes,
    })


# ---------------- CLASS ----------------

from .pricing import PLAN_LIMITS

@login_required
def create_class(request):
    school = request.user.school
    limits = PLAN_LIMITS[school.plan]

    current_classes = ClassRoom.objects.filter(school=school).count()

    if current_classes >= limits["max_classes"]:
        messages.error(
            request,
            "Class limit reached. Please upgrade your plan."
        )
        return redirect("pricing")

    if request.method == "POST":
        ClassRoom.objects.create(
            school=school,
            name=request.POST["name"]
        )
        return redirect("dashboard")

    return render(request, "create_class.html")


# ---------------- STUDENT ----------------
@login_required
def add_student(request):
    school = request.user.school
    limits = PLAN_LIMITS[school.plan]

    total_students = Student.objects.filter(school=school).count()

    if total_students >= limits["max_students"]:
        messages.error(
            request,
            "Student limit reached. Upgrade your plan."
        )
        return redirect("pricing")

    classes = ClassRoom.objects.filter(school=school)

    if request.method == "POST":
        classroom = get_object_or_404(
            ClassRoom, id=request.POST["class_id"], school=school
        )

        if classroom.is_full():
            messages.error(request, "Class is full")
            return redirect("add_student")

        user = User.objects.create_user(
            username=request.POST["username"],
            password=request.POST["password"]
        )

        Student.objects.create(
            user=user,
            school=school,
            school_class=classroom,
            roll_no=request.POST["roll_no"],
            parent_phone=request.POST["parent_phone"]
        )

        return redirect("dashboard")

    return render(request, "add_student.html", {"classes": classes})
# ---------------- NOTES ----------------

@login_required
def upload_note(request):
    classes = ClassRoom.objects.filter(school=request.user.school)

    if request.method == "POST":
        classroom = get_object_or_404(
            ClassRoom,
            id=request.POST["class_id"],
            school=request.user.school
        )

        Note.objects.create(
            classroom=classroom,
            title=request.POST["title"],
            file=request.FILES["file"]
        )

        return redirect("school_notes")

    return render(request, "upload_note.html", {"classes": classes})


@login_required
def school_notes(request):
    notes = Note.objects.filter(classroom__school=request.user.school)
    return render(request, "school_notes.html", {"notes": notes})


@login_required
def student_notes(request):
    student = get_object_or_404(Student, user=request.user)
    notes = Note.objects.filter(classroom=student.school_class)
    return render(request, "student_notes.html", {"notes": notes})


# ---------------- TESTS ----------------

@login_required
def create_test(request):
    school = request.user.school
    limits = PLAN_LIMITS[school.plan]

    if not limits["can_create_test"]:
        messages.error(
            request,
            "Tests are not available in Starter plan."
        )
        return redirect("pricing")

    classes = ClassRoom.objects.filter(school=school)

    if request.method == "POST":
        classroom = get_object_or_404(
            ClassRoom,
            id=request.POST["classroom"],
            school=school
        )

        test = Test.objects.create(
            classroom=classroom,
            title=request.POST["title"],
            date=request.POST.get("date")
        )

        return redirect("add_question", test_id=test.id)

    return render(request, "create_test.html", {"classes": classes})

# @login_required
# def school_tests(request):
#     tests = Test.objects.filter(classroom__school=request.user.school)
#     return render(request, "school_tests.html", {"tests": tests})


@login_required
def student_tests(request):
    student = get_object_or_404(Student, user=request.user)
    tests = Test.objects.filter(classroom=student.school_class)
    return render(request, "student_tests.html", {"tests": tests})




from django.contrib.auth import authenticate, login
from django.shortcuts import render, redirect


def student_login(request):
    if request.method == "POST":
        username = request.POST["username"]
        password = request.POST["password"]

        user = authenticate(request, username=username, password=password)
        if user:
            login(request, user)
            return redirect("student_dashboard")

    return render(request, "student_login.html")


from django.contrib.auth.decorators import login_required
from .models import Student, Note, Test


@login_required
def student_dashboard(request):
    # ❌ If logged-in user is a School admin, block access
    if hasattr(request.user, "school"):
        return HttpResponseForbidden("School admin cannot access student dashboard")

    # ✅ Fetch student linked to logged-in user
    student = Student.objects.filter(user=request.user).select_related("school_class").first()

    # ❌ If user is not a student
    if not student:
        return HttpResponseForbidden("You are not a student")

    notes = Note.objects.filter(classroom=student.school_class)
    tests = Test.objects.filter(classroom=student.school_class)

    return render(request, "student_dashboard.html", {
        "student": student,
        "notes": notes,
        "tests": tests
    })



@login_required
def school_tests(request):
    tests = Test.objects.filter(classroom__school=request.user.school)
    return render(request, "school_tests.html", {"tests": tests})



@login_required
def add_question(request, test_id):
    test = get_object_or_404(
        Test,
        id=test_id,
        classroom__school=request.user.school
    )

    if request.method == "POST":
        question_type = request.POST.get("question_type")

        Question.objects.create(
            test=test,
            question=request.POST.get("question"),
            question_type=question_type,
            option_a=request.POST.get("option_a", ""),
            option_b=request.POST.get("option_b", ""),
            option_c=request.POST.get("option_c", ""),
            option_d=request.POST.get("option_d", ""),
            correct_answer=request.POST.get("correct_answer", "")
        )

        return redirect("view_questions", test_id=test.id)

    return render(request, "add_question.html", {"test": test})


@login_required
def view_questions(request, test_id):
    test = get_object_or_404(
        Test,
        id=test_id,
        classroom__school=request.user.school
    )

    questions = Question.objects.filter(test=test)

    return render(request, "view_questions.html", {
        "test": test,
        "questions": questions
    })


@login_required
def attempt_test(request, test_id):
    student = get_object_or_404(Student, user=request.user)

    test = get_object_or_404(
        Test,
        id=test_id,
        classroom=student.school_class
    )

    questions = Question.objects.filter(test=test)

    if request.method == "POST":
        score = 0

        for q in questions:
            answer = request.POST.get(str(q.id))
            if answer and answer == q.correct_answer:
                score += 1

        Result.objects.create(
            student=student,
            test=test,
            score=score
        )

        messages.success(request, "Test submitted successfully!")
        return redirect("student_dashboard")

    return render(request, "attempt_test.html", {
        "test": test,
        "questions": questions
    })


@login_required
def submit_test(request, test_id):
    test = get_object_or_404(Test, id=test_id)
    student = get_object_or_404(Student, user=request.user)
    questions = Question.objects.filter(test=test)

    score = 0

    for q in questions:
        selected = request.POST.get(f"q{q.id}")
        if selected and selected == q.correct_answer:
            score += 1

    result = Result.objects.create(
        student=student,
        test=test,
        score=score
    )

    return redirect("show_result", result_id=result.id)
@login_required
def show_results(request):
    student = get_object_or_404(Student, user=request.user)
    results = Result.objects.filter(student=student)

    return render(request, "student_results.html", {
        "results": results
    })



@login_required
def school_students(request):
    # Ensure logged-in user is a school admin
    school = get_object_or_404(School, admin=request.user)

    students = Student.objects.filter(school=school).select_related(
        "user", "school_class"
    )

    return render(request, "school_students.html", {
        "school": school,
        "students": students
    })

@login_required
def school_classes(request):
    # Ensure logged-in user is school admin
    school = get_object_or_404(School, admin=request.user)

    classes = ClassRoom.objects.filter(school=school)

    return render(request, "school_classes.html", {
        "school": school,
        "classes": classes
    })