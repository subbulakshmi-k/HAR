# D:\\Project folder\\har_project\\activity\\views.py

from django.shortcuts import render, redirect, get_object_or_404
from django.http import JsonResponse, HttpResponse
from django.contrib import messages
from django.views.generic import View, CreateView, ListView, UpdateView, DeleteView
from django.urls import reverse_lazy
from .models import StudentFeedback
from .forms import StudentFeedbackForm
from django.views import View
from django.views.generic import ListView
from django.contrib.auth import (
    login as auth_login, 
    authenticate, 
    logout, 
    get_user_model,
    login
)
from django.contrib.auth.decorators import login_required
from django.contrib.auth.mixins import LoginRequiredMixin
from django.contrib.auth.views import LoginView
from django.contrib.auth.forms import AuthenticationForm, UserCreationForm
from django.conf import settings
from django.contrib.sites.shortcuts import get_current_site
from django.template.loader import render_to_string
from django.urls import reverse_lazy
from django.utils.http import urlsafe_base64_encode, urlsafe_base64_decode
from django.utils.encoding import force_bytes, force_str as force_text
from django.core.mail import EmailMessage
from django.contrib.auth.tokens import default_token_generator
from django.contrib.auth.models import User

# Local imports
from .models import HARFeedback, Feedback, StudentFeedback
from .forms import HARFeedbackForm, FeedbackForm, StudentFeedbackForm  # Import directly as HARFeedbackForm
from django.contrib.auth.decorators import login_required
from django.utils.decorators import method_decorator

# Optional: Add login_required decorator if only logged-in users can give feedback
@method_decorator(login_required, name='dispatch')
class HARFeedbackView(View):
    """Handles the Feedback Form submission for the HAR System."""
    template_name = 'activity/har_feedback.html'
    
    def get(self, request, *args, **kwargs):
        """Displays the empty feedback form."""
        form = HARFeedbackForm(user=request.user if request.user.is_authenticated else None)
        return render(request, self.template_name, {'form': form, 'title': 'HAR System Feedback'})
    
    def post(self, request, *args, **kwargs):
        """Handles form submission, saves data, and returns appropriate response."""
        form = HARFeedbackForm(request.POST, user=request.user if request.user.is_authenticated else None)
        is_ajax = request.headers.get('X-Requested-With') == 'XMLHttpRequest'

        if form.is_valid():
            try:
                # Data is valid, save it
                feedback = form.save(commit=False)
                if request.user.is_authenticated:
                    feedback.user = request.user
                feedback.save()
                
                # Log the activity
                from .models import UserActivity
                UserActivity.log_activity(
                    user=request.user if request.user.is_authenticated else None,
                    activity_type='feedback_submitted',
                    request=request,
                    feedback_id=feedback.id
                )
                
                if is_ajax:
                    return JsonResponse({
                        'success': True,
                        'message': 'Thank you! Your feedback has been submitted successfully.',
                        'redirect': reverse_lazy('activity:about')
                    })

                # For non-AJAX, show success message on feedback page and redirect to about after
                messages.success(request, "Thank you! Your feedback has been submitted successfully.")
                # Render the feedback page with empty form and success message
                form = HARFeedbackForm(user=request.user if request.user.is_authenticated else None)
                return render(request, self.template_name, {'form': form, 'title': 'HAR System Feedback', 'submitted': True})
                
            except Exception as e:
                import traceback
                print(traceback.format_exc())  # Log the full traceback
                if is_ajax:
                    return JsonResponse({
                        'success': False,
                        'errors': {'__all__': [str(e)]},
                        'message': 'Failed to submit feedback. Please try again.'
                    }, status=400)
                messages.error(request, f"An error occurred: {str(e)}")
        
        # If we get here, there were validation errors
        if is_ajax:
            # Format errors to be more user-friendly
            errors = {}
            for field, field_errors in form.errors.items():
                field_name = field.replace('_', ' ').title()
                errors[field] = [f"{field_name}: {error}" for error in field_errors]
            
            return JsonResponse({
                'success': False,
                'errors': errors,
                'message': 'Please correct the errors below.'
            }, status=400)
            
        # For non-AJAX requests, just re-render the form with errors
        return render(request, 'activity/har_feedback.html', {'form': form})

# Add other views below this line if needed

class FeedbackThanksView(View):
    """Displays a thank you page after feedback submission."""
    def get(self, request):
        return render(request, 'activity/feedback_thanks.html')

class StudentFeedbackView(CreateView):
    model = StudentFeedback
    form_class = StudentFeedbackForm
    template_name = 'activity/student_feedback.html'
    success_url = reverse_lazy('activity:student_feedback_thanks')

    def form_valid(self, form):
        response = super().form_valid(form)
        messages.success(self.request, 'Thank you for your feedback! We have received your submission.')
        return response

def student_feedback_thanks(request):
    return render(request, 'activity/feedback_thanks.html', {'title': 'Thank You'})

@login_required
def student_feedback(request):
    """Handle student feedback submission (legacy view)."""
    return redirect('activity:feedback')  # Redirect to the class-based view

@login_required
def feedback_thanks(request):
    # Show feedback thanks page
    return render(request, 'activity/feedback_thanks.html')

class FeedbackFormView(View):
    """View for handling feedback form submission."""
    template_name = 'activity/feedback_form.html'
    form_class = FeedbackForm
    success_url = reverse_lazy('activity:feedback_thanks')

    def get(self, request, *args, **kwargs):
        form = self.form_class()
        return render(request, self.template_name, {'form': form})

    def post(self, request, *args, **kwargs):
        form = self.form_class(request.POST)
        if form.is_valid():
            feedback = form.save(commit=False)
            if request.user.is_authenticated:
                feedback.user = request.user
            feedback.save()
            
            # Log the activity
            from .models import UserActivity
            UserActivity.log_activity(
                user=request.user if request.user.is_authenticated else None,
                activity_type='feedback_submitted',
                request=request,
                feedback_id=feedback.id
            )
            
            messages.success(request, 'Thank you for your feedback! We appreciate your time and input.')
            return redirect(self.success_url)
            
        return render(request, self.template_name, {'form': form})

def home(request):
    """Home page view."""
    if not request.user.is_authenticated:
        return redirect('activity:login')
    return render(request, 'activity/home.html')

@login_required
def activity_view(request):
    """Activity page view."""
    return render(request, 'activity/activity.html')

@login_required
def predict(request):
    """Predict page view."""
    return render(request, 'activity/predict.html')

@login_required
def video_feed(request):
    """Video feed view."""
    # Assuming this is for video streaming, implement accordingly
    return HttpResponse("Video feed not implemented yet.")

@login_required
def about(request):
    """About page view."""
    return render(request, 'activity/about.html')


class FeedbackListView(LoginRequiredMixin, ListView):
    """View for displaying user's feedback history."""
    model = HARFeedback
    template_name = 'activity/feedback_list.html'
    context_object_name = 'feedbacks'
    paginate_by = 10
    
    def get_queryset(self):
        if self.request.user.is_staff:
            return HARFeedback.objects.all().order_by('-created_at')
        return HARFeedback.objects.filter(user=self.request.user).order_by('-created_at')

from django.contrib.auth.views import LoginView as BaseLoginView

class CustomLoginView(View):
    template_name = 'activity/login.html'
    
    def get(self, request, *args, **kwargs):
        if request.user.is_authenticated:
            return redirect('activity:home')
        form = AuthenticationForm()
        next_url = request.GET.get('next', '')
        return render(request, self.template_name, {
            'form': form,
            'next': next_url
        })
    
    def post(self, request, *args, **kwargs):
        if request.user.is_authenticated:
            return redirect('activity:home')
            
        form = AuthenticationForm(request, data=request.POST)
        if form.is_valid():
            username = form.cleaned_data.get('username')
            password = form.cleaned_data.get('password')
            user = authenticate(username=username, password=password)
            
            if user is not None:
                login(request, user)
                next_url = request.POST.get('next', '')
                if next_url:
                    return redirect(next_url)
                return redirect('activity:home')
        
        # If we get here, there was an error
        messages.error(request, 'Invalid username or password.')
        return render(request, self.template_name, {
            'form': form,
            'next': request.POST.get('next', '')
        })

from accounts.forms import CustomUserCreationForm

def register(request):
    if request.user.is_authenticated:
        return redirect('activity:home')
        
    if request.method == 'POST':
        form = CustomUserCreationForm(request.POST)
        if form.is_valid():
            try:
                user = form.save(commit=False)
                user.is_active = False  # User will be activated after email verification
                user.save()
                
                # Send verification email
                current_site = get_current_site(request)
                mail_subject = 'Activate your HAR System account.'
                
                # Generate verification URL
                uid = urlsafe_base64_encode(force_bytes(user.pk))
                token = default_token_generator.make_token(user)
                verification_url = f"http://{current_site.domain}/accounts/verify-email/{uid}/{token}/"
                
                # Render email content
                message = render_to_string('registration/email_verification_email.html', {
                    'user': user,
                    'verification_url': verification_url,
                    'domain': current_site.domain,
                })
                
                # Send email
                email = EmailMessage(
                    mail_subject,
                    message,
                    from_email=settings.DEFAULT_FROM_EMAIL,
                    to=[user.email]
                )
                email.content_subtype = 'html'  # This is required to send HTML email
                email.send()
                
                messages.success(request, 'Registration successful! Please check your email to verify your account.')
                return redirect('activity:email_verification_sent')
                
            except Exception as e:
                messages.error(request, f'Error during registration: {str(e)}')
        else:
            # If form is not valid, collect error messages
            for field, errors in form.errors.items():
                for error in errors:
                    messages.error(request, f"{field.title()}: {error}")
    else:
        form = CustomUserCreationForm()
    
    return render(request, 'activity/register.html', {'form': form})

def verify_email(request, uidb64, token):
    try:
        uid = force_text(urlsafe_base64_decode(uidb64))
        user = User.objects.get(pk=uid)
    except (TypeError, ValueError, OverflowError, User.DoesNotExist) as e:
        user = None
        print(f"Error during email verification: {e}")

    if user is not None and default_token_generator.check_token(user, token):
        if user.is_active:
            messages.info(request, 'Your account is already activated. Please log in.')
            return redirect('activity:login')
            
        user.is_active = True
        user.email_verified = True
        user.save()
        messages.success(request, 'Your email has been verified successfully! You can now log in.')
        return redirect('activity:login')
    else:
        messages.error(request, 'The verification link is invalid or has expired. Please request a new one.')
        return redirect('activity:register')

def email_verification_success(request):
    """Display success page after email verification."""
    return render(request, 'registration/email_verification_success.html')

def email_verification_sent(request):
    """Display page after sending verification email."""
    return render(request, 'registration/email_verification_sent.html')

@login_required
def profile_view(request):
    """Profile page view with recent activities."""
    from .models import UserActivity
    
    # Get the last 5 activities
    recent_activities = UserActivity.objects.filter(user=request.user).order_by('-timestamp')[:5]
    
    context = {
        'user': request.user,
        'last_login': request.user.last_login.strftime('%B %d, %Y %I:%M %p') if request.user.last_login else 'Never',
        'is_email_verified': hasattr(request.user, 'email_verified') and request.user.email_verified,
        'recent_activities': recent_activities,
        'activity_count': UserActivity.objects.filter(user=request.user).count()
    }
    return render(request, 'activity/profile.html', context)


def profile_edit(request):
    """Handle profile update."""
    if not request.user.is_authenticated:
        messages.error(request, 'You need to be logged in to edit your profile.')
        return redirect('activity:login')
        
    if request.method == 'POST':
        try:
            user = request.user
            user.first_name = request.POST.get('first_name', user.first_name).strip()
            user.last_name = request.POST.get('last_name', user.last_name).strip()
            
            new_email = request.POST.get('email', '').strip()
            if new_email and new_email != user.email:
                # Check if email is already in use
                from django.contrib.auth import get_user_model
                User = get_user_model()
                if User.objects.filter(email=new_email).exclude(pk=user.pk).exists():
                    messages.error(request, 'This email is already in use by another account.')
                else:
                    user.email = new_email
            
            user.save()
            
            # Log the profile update activity
            from .models import UserActivity
            UserActivity.log_activity(
                user=request.user,
                activity_type='profile_update',
                request=request,
                details={
                    'fields_updated': [
                        k for k in ['first_name', 'last_name', 'email'] 
                        if getattr(user, k) != request.POST.get(k, '')
                    ]
                }
            )
            
            messages.success(request, 'Your profile was successfully updated!')
            return redirect('activity:profile')
            
        except Exception as e:
            messages.error(request, f'Error updating profile: {str(e)}')
            
    # For GET request or if there's an error, show the edit form
    return render(request, 'activity/profile_edit.html')


@login_required
def activity_logs(request):
    """View all user activities with pagination."""
    from django.core.paginator import Paginator, EmptyPage, PageNotAnInteger
    from .models import UserActivity

    if request.method == 'POST' and 'clear_logs' in request.POST:
        # Clear all activity logs for the user
        UserActivity.objects.filter(user=request.user).delete()
        messages.success(request, 'All activity logs have been cleared.')
        return redirect('activity:activity_logs')

    activities_list = UserActivity.objects.filter(user=request.user).order_by('-timestamp')

    # Paginate with 10 items per page
    paginator = Paginator(activities_list, 10)
    page = request.GET.get('page', 1)

    try:
        activities = paginator.page(page)
    except PageNotAnInteger:
        activities = paginator.page(1)
    except EmptyPage:
        activities = paginator.page(paginator.num_pages)

    return render(request, 'activity/activity_logs.html', {
        'activities': activities,
        'activity_count': activities_list.count()
    })
