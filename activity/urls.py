from django.urls import path, reverse_lazy, include
from django.views.decorators.http import require_http_methods
from django.contrib.auth import views as auth_views
from django.contrib.auth.decorators import login_required
from . import views
from .views import HARFeedbackView, FeedbackThanksView, student_feedback, feedback_thanks, FeedbackFormView, StudentFeedbackView

app_name = 'activity'

urlpatterns = [
    # Main pages
    path('', views.home, name='home'),
    path('activity/', views.activity_view, name='activity'),
    path('predict/', views.predict, name='predict'),
    path('video_feed/', views.video_feed, name='video_feed'),
    path('about/', views.about, name='about'),
    # Feedback URLs
    path('feedback/', HARFeedbackView.as_view(), name='feedback'),
    path('feedback/new/', FeedbackFormView.as_view(), name='feedback_form'),
    path('feedback/thanks/', FeedbackThanksView.as_view(), name='feedback_thanks'),
    
    # Authentication URLs
    path('login/', views.CustomLoginView.as_view(), name='login'),
    path('logout/', auth_views.LogoutView.as_view(next_page='activity:login', http_method_names=['post']), name='logout'),
    path('register/', views.register, name='register'),
    
    # Email verification URLs
    path('verify_email/<uidb64>/<token>/', views.verify_email, name='verify_email'),
    path('email-verification/success/', views.email_verification_success, name='email_verification_success'),
    path('email-verification/sent/', views.email_verification_sent, name='email_verification_sent'),
    path('student-feedback/', StudentFeedbackView.as_view(), name='student_feedback'),
    path('student-feedback/thanks/', views.student_feedback_thanks, name='student_feedback_thanks'),
    path('profile/', views.profile_view, name='profile'),
    path('profile/edit/', views.profile_edit, name='profile_edit'),
    path('profile/activity-logs/', views.activity_logs, name='activity_logs'),
    
    # Password reset URLs
    path('password_reset/', auth_views.PasswordResetView.as_view(
        template_name='activity/password_reset.html',
        email_template_name='activity/password_reset_email.html',
        subject_template_name='activity/password_reset_subject.txt',
        success_url=reverse_lazy('activity:password_reset_done')
    ), name='password_reset'),
    path('password_reset/done/', auth_views.PasswordResetDoneView.as_view(
        template_name='activity/password_reset_done.html'
    ), name='password_reset_done'),
    path('reset/<uidb64>/<token>/', auth_views.PasswordResetConfirmView.as_view(
        template_name='activity/password_reset_confirm.html',
        success_url=reverse_lazy('activity:password_reset_complete')
    ), name='password_reset_confirm'),
    path('reset/done/', auth_views.PasswordResetCompleteView.as_view(
        template_name='activity/password_reset_complete.html'
    ), name='password_reset_complete'),
    
    # Password change URLs
    path('password/change/',
        login_required(auth_views.PasswordChangeView.as_view(
            template_name='activity/password_change.html',
            success_url=reverse_lazy('activity:password_change_done')
        )),
        name='password_change'
    ),
    path('password/change/done/',
        login_required(auth_views.PasswordChangeDoneView.as_view(
            template_name='activity/password_change_done.html'
        )),
        name='password_change_done'
    ),
    path('my-feedback/', 
        login_required(views.FeedbackListView.as_view()),
        name='my_feedback'
    ),
]
