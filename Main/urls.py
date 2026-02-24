from django.urls import path
from .views import *

urlpatterns = [
    path("", home, name="home"),
    path("login", login_view, name="login"),
    path("register/", register, name="register"),
    path("logout/", logout_view, name="logout"),
    path("contact/", contact_page, name="contact"),
    path("dashboard/", dashboard, name="dashboard"),
    path("features/", feature_page, name="features"),
    path("class/create/", create_class, name="create_class"),
    path("pricing/", pricing_page, name="pricing"),
    path("student/add/", add_student, name="add_student"),

    path("notes/upload/", upload_note, name="upload_note"),
    path("notes/school/", school_notes, name="school_notes"),
    path("notes/student/", student_notes, name="student_notes"),

    path("tests/create/", create_test, name="create_test"),
    path("tests/school/", school_tests, name="school_tests"),
    path("tests/student/", student_tests, name="student_tests"),

    path("student/login/", student_login, name="student_login"),
    path("student/dashboard/", student_dashboard, name="student_dashboard"),

    path("tests/<int:test_id>/questions/add/", add_question, name="add_question"),
    path("tests/<int:test_id>/questions/", view_questions, name="view_questions"),
    path("attempt-test/<int:test_id>/", attempt_test, name="attempt_test"),
    # path("test/<int:test_id>/attempt/", views.attempt_test, name="attempt_test"),
    path("test/<int:test_id>/submit/",submit_test, name="submit_test"),
    path("results/", show_results, name="show_results"),
    path("school/students/", school_students, name="school_students"),
    path("school/classes/", school_classes, name="school_classes"),
]