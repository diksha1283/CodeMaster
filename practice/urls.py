from django.urls import path
from . import views

urlpatterns = [

    # HOME
    path('', views.home, name='home'),

    # CODING QUESTIONS
    path(
        'question/<int:id>/',
        views.question_detail,
        name='question_detail'
    ),

    path(
        'question/<int:id>/solve/',
        views.mark_solved,
        name='mark_solved'
    ),

    # SOLVED QUESTIONS
    path(
        'my-solved-questions/',
        views.my_solved_questions,
        name='my_solved_questions'
    ),

    # AUTHENTICATION
    path('register/', views.register, name='register'),
    path('login/', views.user_login, name='login'),
    path('logout/', views.user_logout, name='logout'),

    # CODE EXECUTION
    path('run-code/', views.run_code, name='run_code'),

    # LEADERBOARD
    path('leaderboard/', views.leaderboard, name='leaderboard'),

    # PROFILE
    path('profile/', views.profile, name='profile'),

    # DAILY CODING CHALLENGE
    path(
        'daily-challenge/',
        views.daily_challenge,
        name='daily_challenge'
    ),

    # CODING CHALLENGE CALENDAR
    path(
        'challenge-calendar/',
        views.daily_challenge_calendar,
        name='daily_challenge_calendar'
    ),

    # NOTIFICATIONS
    path(
        'notifications/',
        views.notifications,
        name='notifications'
    ),

    path(
        'notifications/<int:id>/read/',
        views.mark_notification_read,
        name='mark_notification_read'
    ),

    path(
        'notifications/read-all/',
        views.mark_all_notifications_read,
        name='mark_all_notifications_read'
    ),
    path(
        'notifications/delete/<int:id>/',
        views.delete_notification,
        name='delete_notification'
    ),
    path(
    'notifications/delete-all/',
    views.delete_all_notifications,
    name='delete_all_notifications'
),


]