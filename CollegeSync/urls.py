"""
URL configuration for CollegeSync project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/4.2/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
from django.contrib import admin
from django.urls import path
from . import views  
from django.conf import settings
from django.conf.urls.static import static

# urlpatterns = [
#     path('admin/', admin.site.urls),
#     path('', views.index, name='index'),   
#     path('login/', views.login_view, name='login'),  # Login page
#     path('signup/', views.signup_view, name='signup'),  # add this
#     path("faculty/signup/", views.faculty_signup_view, name="faculty_signup"),
#     path("faculty/login/", views.faculty_login_view, name="faculty_login"),
#     path("department/add/", views.add_department_view, name="add_department"),
#     path("lg", views.login_portal_view, name="login_portal"),



# ]
urlpatterns = [
    path('admin/', admin.site.urls),
    path('index', views.index, name='index'),   
    path('login/', views.login_view, name='login'),
    path('signup/', views.signup_view, name='signup'),
    
    # Faculty
    path("faculty/signup/", views.faculty_signup_view, name="faculty_signup"),
    path("faculty/login/", views.faculty_login_view, name="faculty_login"),
    path('fac_logout/', views.faculty_logout_view, name='faculty_logout'),
    path('fac_dashboard/', views.faculty_dashboard_view, name='faculty_dashboard'),
    path('fac_students/', views.faculty_view_students, name='faculty_view_students'),
    path('faculty/assignment/create/', views.create_assignment, name='faculty_add_assignment'),  # create assignment
    path('faculty/assignment/<int:assignment_id>/submissions/', views.view_submissions, name='faculty_view_submissions'),  # view submissions
    path('attendance/faculty/', views.faculty_mark_attendance, name='faculty_mark_attendance'),
    path('attendance/student/<int:student_id>/', views.student_attendance_view, name='student_attendance'),
    path('faculty/assignment/<int:assignment_id>/delete/', views.faculty_delete_assignment, name='faculty_delete_assignment'),
    path('faculty/events/create/', views.faculty_create_event_view, name='faculty_create_event'),
    path('student/<int:student_id>/department-events/', views.student_faculty_event_list_view, name='student_faculty_event_list'),
    path('faculty/events/', views.faculty_event_list_view, name='faculty_event_list'),
    path('faculty/event/delete/<int:event_id>/', views.delete_event_view, name='delete_event_fac'),
    path('faculty/event/reminder/<int:event_id>/', views.send_event_reminder_views, name='send_event_reminders'),



    # Management
    path("management/signup/", views.management_signup_view, name="management_signup"),
    path("management/login/", views.management_login_view, name="management_login"),
    path("management/logout/", views.management_logout, name="management_logout"),
    path('management/', views.management_dashboard, name='management_dashboard'),
    path('management/department/add/', views.add_department_view, name='add_department'),
    path('management/students/', views.management_view_students, name='management_view_students'),
    path('management/events/create/', views.create_event_view, name='create_event'),
    path('student/delete/<int:pk>/', views.delete_student, name='delete_student'),
    path('events/', views.management_event_list_view, name='management_event_list'),
    path('event/delete/<int:pk>/', views.delete_event, name='delete_event'),
    # Student
    path('student/<int:student_id>/assignments/', views.view_assignments_for_student, name='view_assignments_for_student'),  # list assignments
    path('student/<int:student_id>/dashboard/', views.student_dashboard_view, name='student_dashboard'),
    path('student/<int:student_id>/profile/', views.student_profile_view, name='student_profile'),
    path('student/logout/', views.student_logout_view, name='student_logout'),
    path('student/<int:student_id>/events/', views.student_event_list_view, name='student_event_list'),
    path('student/assignment/<int:assignment_id>/upload/', views.upload_assignment, name='student_upload_assignment'),  # student upload
    path('student/<str:student_id>/faculty-events/', views.student_faculty_event_list_view, name='student_faculty_event_list'),


    # Events
    path('events/', views.event_list_view, name='event_list'),
    path('event/reminder/<int:event_id>/', views.send_event_reminder_view, name='send_event_reminder'),

    # Login portal
    path('', views.login_portal_view, name="login_portal"),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)