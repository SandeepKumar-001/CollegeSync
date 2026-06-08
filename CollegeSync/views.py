# CollegeSync/views.py

from django.shortcuts import render, redirect
from users.forms import StudentRegistrationForm, StudentLoginForm, FacultyRegistrationForm, DepartmentForm ,ManagementLoginForm, ManagementRegistrationForm
from users.models import Student ,Faculty ,Department ,Management
from django.contrib.auth.backends import BaseBackend
from django.contrib.auth.hashers import check_password
from django.contrib.auth import authenticate, login
from assignments.forms import AssignmentForm
from django.conf import settings
from django.core.mail import send_mail
from django.shortcuts import render, redirect, get_object_or_404
from assignments.models import Assignment ,AssignmentSubmission
from assignments.forms import AssignmentSubmissionForm
from events.models import Event ,FacultyEvent
from events.forms import EventForm , FacultyEventForm
from django.urls import reverse
from django.contrib.auth.decorators import login_required
from attendance.models import Attendance
from attendance.forms import AttendanceForm
from django.utils import timezone
from django.contrib import messages
from events.models import FacultyEvent




# =========================================================
# Standard Views
# =========================================================

#login portal

def login_portal_view(request):
    return render(request, "login_portal.html")



def index(request):
    return render(request, "index.html")
# =========================================================
# Student
# =========================================================

def signup_view(request):
    # 1. Handle POST Request (Form Submission)
    if request.method == "POST":
        form = StudentRegistrationForm(request.POST) 
        
        if form.is_valid():
            form.save()
            # Redirect assuming 'login' is the name of your login URL
            return redirect("login") 
        
    # 2. Handle GET Request (Page Load)
    else:
        # Create a blank form instance
        form = StudentRegistrationForm()

    return render(request, 'stureg.html', {"form": form})


# =========================================================
# Custom Authentication Backend
# =========================================================

class StudentAuthBackend(BaseBackend):
   def authenticate(self, request, college_id=None, password=None, **kwargs):
        # 1. Look up the student by their college_id
        try:
            student = Student.objects.get(college_id=college_id)
        except Student.DoesNotExist:
            return None
        
        # 2. Verify the password hash
        if check_password(password, student.password):
            return student
        else:
            return None

   def get_user(self, user_id):
        # Essential for Django's session system
        try:
            return Student.objects.get(pk=user_id)
        except Student.DoesNotExist:
            return None

# =========================================================
# Functional Login View
# =========================================================
def login_view(request):
    if request.method == 'POST':
        form = StudentLoginForm(request.POST)
        if form.is_valid():
            college_id = form.cleaned_data.get('college_id')
            password = form.cleaned_data.get('password')

            # Authenticate calls StudentAuthBackend
            user = authenticate(request, college_id=college_id, password=password)

            if user is not None:
                # 🔑 Success: Log in the user
                login(request, user)  

                # ✅ Store student_id in session
                request.session['student_id'] = user.student_id

                return redirect('student_dashboard', student_id=user.student_id)
            else:
                form.add_error(None, "Invalid College ID or password.")
    else:
        form = StudentLoginForm()

    return render(request, 'mlogin.html', {'form': form})

def student_dashboard_view(request, student_id):
    student = get_object_or_404(Student, pk=student_id)
    events = Event.objects.order_by('-event_date')[:5]
    return render(request, 'student_dashboard.html', {
        'student': student,
        'events': events
    })

def student_profile_view(request):
    return render(request, 'student/profile.html') 

from django.contrib.auth import logout

def student_logout_view(request):
    logout(request)
    return redirect('login_portal') 

def student_event_list_view(request, student_id):
    student = get_object_or_404(Student, pk=student_id)
    events = Event.objects.order_by('-event_date')
    return render(request, 'events_list.html', {
        'student': student,
        'events': events
    })

def student_attendance_view(request):
    return render(request, 'student/attendance.html')

# =========================================================
# Faculty
# =========================================================


def faculty_signup_view(request):
    if request.method == "POST":
        form = FacultyRegistrationForm(request.POST)
        if form.is_valid():
            form.save()
            # Redirect to faculty login page after successful registration
            return redirect("faculty_login")
    else:
        form = FacultyRegistrationForm()

    return render(request, 'facreg.html', {"form": form})




def faculty_login_view(request):
    error = None
    if request.method == "POST":
        email = request.POST.get("email")
        password = request.POST.get("password")

        try:
            faculty = Faculty.objects.get(email=email)
            if check_password(password, faculty.password):  # compare hashed password
                # ✅ Set session to keep faculty logged in
                request.session["faculty_id"] = faculty.faculty_id
                request.session["faculty_name"] = faculty.name
                return redirect("faculty_dashboard")
            else:
                error = "Invalid password."
        except Faculty.DoesNotExist:
            error = "No account found with this email."

    return render(request, "faclogin.html", {"error": error})

def faculty_dashboard_view(request):
    # Check if the faculty is logged in
    faculty_id = request.session.get("faculty_id")
    if not faculty_id:
        return redirect("faculty_login")

    # Get faculty object
    faculty = get_object_or_404(Faculty, faculty_id=faculty_id)

    # Get assignments posted by this faculty
    assignments = Assignment.objects.filter(faculty=faculty).order_by('-created_at')

    return render(request, "faculty_dash.html", {
        "faculty": faculty,
        "assignments": assignments,
    })

def faculty_logout_view(request):
    request.session.flush()  # clears the session
    return redirect("login_portal")


# Faculty view students
def faculty_view_students(request):
    faculty_id = request.session.get("faculty_id")
    if not faculty_id:
        return redirect("faculty_login")

    faculty = get_object_or_404(Faculty, faculty_id=faculty_id)
    students = Student.objects.filter(department=faculty.department).order_by("name")
    
    return render(request, "faculty_view_students.html", {
        "faculty": faculty,
        "students": students
    })

def faculty_mark_attendance(request):
    # Placeholder: replace with actual attendance logic
    # Example: show list of students to mark attendance
    students = []  # Replace with actual queryset
    return render(request, "faculty_mark_attendance.html", {"students": students})


# ✅ Faculty delete assignment
def faculty_delete_assignment(request, assignment_id):
    if "faculty_id" not in request.session:
        return redirect("faculty_login")

    assignment = get_object_or_404(Assignment, id=assignment_id)
    # Optional check — make sure only the faculty who created it can delete
    if assignment.faculty.faculty_id != request.session["faculty_id"]:
        messages.error(request, "You are not authorized to delete this assignment.")
        return redirect("faculty_dashboard")

    if request.method == "POST":
        assignment.delete()
        messages.success(request, "Assignment deleted successfully.")
        return redirect("faculty_dashboard")

    # If you want a confirmation page, render it
    return render(request, "faculty_confirm_delete.html", {"assignment": assignment})


# =========================================================
# Department
# =========================================================


def add_department_view(request):
    if request.method == "POST":
        form = DepartmentForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect("add_department")  # redirect to list page or any page you want

    else:
        form = DepartmentForm()

    return render(request, "add_department.html", {"form": form})



# =========================================================
# Management
# =========================================================


# =========================
# Management Signup
# =========================
def management_signup_view(request):
    if request.method == "POST":
        form = ManagementRegistrationForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect("management_login")
    else:
        form = ManagementRegistrationForm()
    return render(request, "management_signup.html", {"form": form})


# =========================
# Management Login
# =========================
def management_login_view(request):
    error = None
    form = ManagementLoginForm(request.POST or None)
    
    if request.method == "POST" and form.is_valid():
        mngmt_id = form.cleaned_data["mngmt_id"]
        password = form.cleaned_data["password"]
        try:
            management = Management.objects.get(mngmt_id=mngmt_id)
            if check_password(password, management.password):
                # ✅ Use consistent session keys
                request.session["mngmt_id"] = management.mngmt_id
                request.session["mngmt_name"] = management.name
                return redirect("management_dashboard")
            else:
                error = "Invalid password."
        except Management.DoesNotExist:
            error = "No account found with this Management ID."

    return render(request, "management_login.html", {"form": form, "error": error})


# =========================
# Management Dashboard
# =========================
def management_dashboard(request):
    # Protect dashboard: only logged-in management can see
    if "mngmt_id" not in request.session:
        return redirect("management_login")

    return render(request, "management.html", {
        "mngmt_name": request.session.get("mngmt_name")
    })

def management_event_list_view(request):
    """
    View to display all events in the management panel.
    """
    events = Event.objects.order_by('-event_date')  # latest events first
    return render(request, 'management_event_list.html', {'events': events})


# =========================
# Management Logout
# =========================
def management_logout(request):
    request.session.flush()  # Clears session completely
    return redirect("login_portal")


# =========================
# Management View All Students
# =========================
def management_view_students(request):
    # Check if management is logged in
    if "mngmt_id" not in request.session:
        return redirect("management_login")

    students = Student.objects.all().order_by("department__name", "name")
    
    return render(request, "management_view_students.html", {
        "students": students
    })


def delete_student(request, pk):
    student = get_object_or_404(Student, pk=pk)
    
    if request.method == "POST":
        student.delete()
        messages.success(request, "Student deleted successfully!")
        return redirect('management_view_students')  # redirect to your student list page

    return render(request, 'delete_student_confirm.html', {'student': student})

# =========================================================
# Assignment
# =========================================================


# ---------------------------
# Faculty: Create assignment
# ---------------------------
def create_assignment(request):
    faculty_id = request.session.get('faculty_id')
    if not faculty_id:
        return redirect('faculty_login')

    faculty = get_object_or_404(Faculty, faculty_id=faculty_id)

    if request.method == "POST":
        form = AssignmentForm(request.POST)
        if form.is_valid():
            assignment = form.save(commit=False)
            assignment.faculty = faculty
            assignment.department = faculty.department
            assignment.save()

            # Notify students via email
            students = Student.objects.filter(department=faculty.department)
            recipient_list = [s.email for s in students if s.email]
            if recipient_list:
                subject = f"New Assignment: {assignment.title}"
                message = (
                    f"A new assignment has been posted for {assignment.department.name} department.\n\n"
                    f"Title: {assignment.title}\n"
                    f"Topic: {assignment.topic}\n\n"
                    f"Please log in to your student portal to upload your submission."
                )
                try:
                    send_mail(subject, message, settings.DEFAULT_FROM_EMAIL, recipient_list)
                except Exception as e:
                    print("Email sending failed:", e)

            return redirect('faculty_dashboard')
    else:
        form = AssignmentForm()

    return render(request, "create_assignment.html", {"form": form, "faculty": faculty})

# ---------------------------
# Student: Upload assignment
# ---------------------------
def upload_assignment(request, assignment_id):
    student_id = request.session.get('student_id')
    if not student_id:
        return redirect('student_login')  # Make sure this URL name exists

    student = get_object_or_404(Student, student_id=student_id)
    assignment = get_object_or_404(Assignment, id=assignment_id)

    if request.method == "POST":
        form = AssignmentSubmissionForm(request.POST, request.FILES)
        if form.is_valid():
            submission = form.save(commit=False)
            submission.assignment = assignment
            submission.student = student
            submission.save()
            return redirect('student_dashboard', student_id=student.student_id)
    else:
        form = AssignmentSubmissionForm()

    return render(request, "upload_assignment.html", {
        "form": form,
        "assignment": assignment,
        "student": student,
    })

# ---------------------------
# Student: View assignments
# ---------------------------
def view_assignments_for_student(request, student_id):
    student = get_object_or_404(Student, student_id=student_id)
    assignments = Assignment.objects.filter(department=student.department).order_by("-created_at")
    return render(request, "view_assignments.html", {"assignments": assignments, "student": student})

# ---------------------------
# Faculty: View submissions for an assignment
# ---------------------------
def view_submissions(request, assignment_id):
    faculty_id = request.session.get('faculty_id')
    if not faculty_id:
        return redirect('faculty_login')

    assignment = get_object_or_404(Assignment, id=assignment_id, faculty__faculty_id=faculty_id)
    students = Student.objects.filter(department=assignment.department)
    submissions = AssignmentSubmission.objects.filter(assignment=assignment)

    submitted_students = [sub.student for sub in submissions]
    not_submitted_students = [s for s in students if s not in submitted_students]

    return render(request, "view_submissions.html", {
        "assignment": assignment,
        "submissions": submissions,
        "not_submitted_students": not_submitted_students,
    })

# =========================================================
# Event
# =========================================================


def create_event_view(request):
    if request.method == "POST":
        form = EventForm(request.POST)
        if form.is_valid():
            event = form.save(commit=False)
            event.created_by = request.user.username if hasattr(request.user, 'username') else 'Admin'
            event.save()

            # Send email to all students
            students = Student.objects.exclude(email__isnull=True).exclude(email__exact='')
            recipient_list = [s.email for s in students]

            subject = f"New Event: {event.title}"
            message = f"{event.description}\n\n Date: {event.event_date}\n\nRegards,\nCollegeSync Team"

            send_mail(subject, message, settings.DEFAULT_FROM_EMAIL, recipient_list, fail_silently=False)

            return redirect('management_dashboard')
    else:
        form = EventForm()

    return render(request, 'create_event.html', {'form': form})


def event_list_view(request):
    events = Event.objects.order_by('-event_date')
    return render(request, 'events_list.html', {'events': events})


def delete_event(request, pk):
    event = get_object_or_404(Event, pk=pk)
    if request.method == "POST":
        event.delete()
        messages.success(request, "Event deleted successfully!")
        return redirect('management_event_list')  # redirect to management event list
    # Optional: show confirmation page
    # return render(request, 'delete_event_confirm.html', {'event': event})



def send_event_reminder_view(request, event_id):
    event = get_object_or_404(Event, id=event_id)

    # Get student emails (just like in create_event_view)
    students = Student.objects.exclude(email__isnull=True).exclude(email__exact='')
    recipient_list = [s.email for s in students]

    subject = f"Reminder: {event.title}"
    message = (
        f"This is a reminder for the upcoming event.\n\n"
        f"Title: {event.title}\n"
        f"Description: {event.description}\n"
        f"Date: {event.event_date}\n\n"
        f"Regards,\nCollegeSync Team"
    )

    if recipient_list:
        send_mail(subject, message, settings.DEFAULT_FROM_EMAIL, recipient_list, fail_silently=False)
        messages.success(request, f"Reminder sent to {len(recipient_list)} students.")
    else:
        messages.warning(request, "No student emails found to send reminder.")

    return redirect('management_event_list')





def faculty_create_event_view(request):
    faculty_id = request.session.get('faculty_id')
    if not faculty_id:
        return redirect('faculty_login')
    faculty = Faculty.objects.get(pk=faculty_id)
    if request.method == "POST":
        form = FacultyEventForm(request.POST)
        if form.is_valid():
            faculty_event = form.save(commit=False)
            faculty_event.created_by = faculty
            faculty_event.department = faculty.department
            faculty_event.save()

            # Email students in the same department
            students = Student.objects.filter(department=faculty.department)\
                        .exclude(email__isnull=True).exclude(email__exact='')
            recipient_list = [s.email for s in students]

            if recipient_list:
                subject = f"New Department Event: {faculty_event.title}"
                message = f"""
Dear Student,
A new event has been scheduled for your department.
Title: {faculty_event.title}
Description: {faculty_event.description}
Date: {faculty_event.event_date}
Regards,
{faculty.name}
"""
                send_mail(subject, message, settings.DEFAULT_FROM_EMAIL, recipient_list, fail_silently=False)
            return redirect('faculty_dashboard')
    else:
        form = FacultyEventForm()
    return render(request, 'faculty_create_event.html', {'form': form})

def student_faculty_event_list_view(request, student_id):
    student = Student.objects.get(pk=student_id)
    events = FacultyEvent.objects.filter(department=student.department).order_by('-event_date')
    return render(request, 'student_faculty_event_list.html', {'events': events})

def faculty_event_list_view(request):
    faculty_id = request.session.get('faculty_id')
    if not faculty_id:
        return redirect('faculty_login')

    faculty = get_object_or_404(Faculty, faculty_id=faculty_id)  # use faculty_id field
    events = FacultyEvent.objects.filter(created_by=faculty)      # use correct model
    return render(request, 'faculty_event_list.html', {'events': events})

def delete_event_view(request, event_id):
    event = get_object_or_404(FacultyEvent, id=event_id)
    event.delete()
    messages.success(request, "Event deleted successfully.")
    return redirect('faculty_event_list')


def send_event_reminder_views(request, event_id):
    event = get_object_or_404(FacultyEvent, id=event_id)

    # Get students in the same department
    student_emails = [s.email for s in Student.objects.filter(department=event.department) if s.email]

    subject = f"Reminder: {event.title}"
    message = f"""
Dear Student,

This is a reminder for the upcoming event:

Title: {event.title}
Description: {event.description}
Date: {event.event_date}

Regards,
{event.created_by.name}
"""

    if student_emails:
        send_mail(subject, message, settings.DEFAULT_FROM_EMAIL, student_emails, fail_silently=False)
        messages.success(request, f"Reminder sent for '{event.title}'")
    else:
        messages.warning(request, f"No students with email found for '{event.title}'")

    return redirect('faculty_event_list')

# =========================================================
# Attendance
# =========================================================



def faculty_mark_attendance(request):
    faculty_id = request.session.get("faculty_id")
    if not faculty_id:
        return redirect("faculty_login")
    
    faculty = get_object_or_404(Faculty, faculty_id=faculty_id)

    if request.method == "POST":
        form = AttendanceForm(faculty.department, request.POST)
        if form.is_valid():
            student = form.cleaned_data['student']
            status = form.cleaned_data['status']
            today = timezone.now().date()
            Attendance.objects.update_or_create(
                student=student,
                date=today,
                defaults={'status': status, 'faculty': faculty}
            )
            return redirect("faculty_mark_attendance")
    else:
        form = AttendanceForm(department=faculty.department)

    today = timezone.now().date()
    students = Student.objects.filter(department=faculty.department)
    attendance_list = Attendance.objects.filter(student__in=students, date=today)

    return render(request, "faculty_mark_attendance.html", {
        "form": form,
        "attendance_list": attendance_list,
        "faculty": faculty,
        "today": today
    })

def student_attendance_view(request, student_id):
    student = get_object_or_404(Student, student_id=student_id)
    attendance_records = Attendance.objects.filter(student=student).order_by("-date")
    return render(request, "student_attendance.html", {
        "attendance_records": attendance_records,
        "student": student
    })
