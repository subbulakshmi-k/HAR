from django.db import models
from django.contrib.auth import get_user_model
from django.utils import timezone
from django.utils.translation import gettext_lazy as _

User = get_user_model()

class UserActivity(models.Model):
    """Model to track user activities in the system."""
    
    class ActivityType(models.TextChoices):
        LOGIN = 'login', _('User Login')
        LOGOUT = 'logout', _('User Logout')
        PASSWORD_CHANGE = 'password_change', _('Password Changed')
        PROFILE_UPDATE = 'profile_update', _('Profile Updated')
        OTHER = 'other', _('Other Activity')
    
    user = models.ForeignKey(
        User, 
        on_delete=models.CASCADE,
        related_name='activities'
    )
    activity_type = models.CharField(
        max_length=20,
        choices=ActivityType.choices,
        default=ActivityType.OTHER
    )
    ip_address = models.GenericIPAddressField(null=True, blank=True)
    user_agent = models.TextField(blank=True)
    timestamp = models.DateTimeField(default=timezone.now)
    details = models.JSONField(default=dict, blank=True)
    
    class Meta:
        verbose_name_plural = 'User Activities'
        ordering = ['-timestamp']
    
    def __str__(self):
        return f"{self.user.username} - {self.get_activity_type_display()} at {self.timestamp}"

    @classmethod
    def log_activity(cls, user, activity_type, request=None, **details):
        """Helper method to log user activities."""
        activity_data = {
            'user': user,
            'activity_type': activity_type,
            'details': details
        }
        
        if request:
            activity_data.update({
                'ip_address': cls.get_client_ip(request),
                'user_agent': request.META.get('HTTP_USER_AGENT', '')
            })
        
        return cls.objects.create(**activity_data)
    
    @staticmethod
    def get_client_ip(request):
        """Get the client's IP address from the request."""
        x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
        if x_forwarded_for:
            ip = x_forwarded_for.split(',')[0]
        else:
            ip = request.META.get('REMOTE_ADDR')
        return ip

class ActivityData(models.Model):
    """Model to store activity prediction data"""
    user = models.ForeignKey(User, on_delete=models.CASCADE, null=True, blank=True)
    timestamp = models.DateTimeField(auto_now_add=True)
    activity_type = models.CharField(max_length=100)
    confidence = models.FloatField()
    data = models.JSONField()

    def __str__(self):
        return f"{self.user.username if self.user else 'Anonymous'}: {self.activity_type} ({self.confidence:.2f}) at {self.timestamp}"

class Feedback(models.Model):
    """Model to store user feedback"""
    FEEDBACK_TYPES = [
        ('bug', 'Bug Report'),
        ('feature', 'Feature Request'),
        ('general', 'General Feedback'),
    ]
    
    user = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True)
    feedback_type = models.CharField(max_length=20, choices=FEEDBACK_TYPES)
    subject = models.CharField(max_length=200)
    message = models.TextField()
    email = models.EmailField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    is_resolved = models.BooleanField(default=False)

    def __str__(self):
        return f"{self.get_feedback_type_display()}: {self.subject}"


class HARFeedback(models.Model):
    """Model to store HAR system feedback."""
    class UserExperience(models.TextChoices):
        STRONGLY_AGREE = 'strongly_agree', _('Strongly Agree')
        AGREE = 'agree', _('Agree')
        NEUTRAL = 'neutral', _('Neutral')
        DISAGREE = 'disagree', _('Disagree')
        STRONGLY_DISAGREE = 'strongly_disagree', _('Strongly Disagree')
    
    class BooleanChoice(models.TextChoices):
        YES = 'yes', _('Yes')
        NO = 'no', _('No')
        MAYBE = 'maybe', _('Maybe')
    
    # User information
    user = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True)
    created_at = models.DateTimeField(_('Created at'), default=timezone.now)
    
    # User Experience & Reliability
    user_experience = models.CharField(
        _('User Interface is simple and friendly for caregivers'),
        max_length=20,
        choices=UserExperience.choices
    )
    
    emergency_button_helpful = models.BooleanField(
        _('Emergency button and wearables are helpful'),
        help_text=_('Whether emergency button and wearables are helpful for elderly people')
    )
    
    # Technical Aspects
    battery_handling = models.CharField(
        _('Battery life and connectivity handling'),
        max_length=20,
        choices=UserExperience.choices
    )
    
    support_development = models.PositiveSmallIntegerField(
        _('Support for project development'),
        choices=[(i, str(i)) for i in range(1, 6)],
        help_text=_('Rating from 1 (Very Poor) to 5 (Excellent)')
    )
    
    real_world_performance = models.CharField(
        _('Expected real-world performance'),
        max_length=20,
        choices=UserExperience.choices
    )
    
    # Activity Recognition
    activities_achievable = models.CharField(
        _('Selected activities are achievable'),
        max_length=20,
        choices=UserExperience.choices
    )
    
    # Technical Feasibility
    sensors_effective = models.CharField(
        _('Chosen sensors are effective'),
        max_length=10,
        choices=BooleanChoice.choices
    )
    
    architecture_efficient = models.CharField(
        _('System architecture is efficient'),
        max_length=10,
        choices=BooleanChoice.choices
    )
    
    model_interpretable = models.CharField(
        _('Model is interpretable for health applications'),
        max_length=10,
        choices=BooleanChoice.choices
    )
    
    requirements_feasible = models.CharField(
        _('System requirements are feasible'),
        max_length=20,
        choices=UserExperience.choices
    )
    
    # Additional comments
    comments = models.TextField(
        _('Additional comments'),
        blank=True,
        null=True,
        help_text=_('Any additional feedback or suggestions')
    )
    
    class Meta:
        verbose_name = _('HAR Feedback')
        verbose_name_plural = _('HAR Feedback')
        ordering = ['-created_at']
    
    def __str__(self):
        username = self.user.username if self.user else 'Anonymous'
        return f"HAR Feedback from {username} on {self.created_at.strftime('%Y-%m-%d')}"


class StudentFeedback(models.Model):
    name = models.CharField(max_length=100)
    email = models.EmailField()
    phone = models.CharField(max_length=15)
    age = models.PositiveIntegerField()
    
    GENDER_CHOICES = [
        ('male', 'Male'),
        ('female', 'Female'),
        ('other', 'Other'),
        ('prefer_not_to_say', 'Prefer not to say')
    ]
    gender = models.CharField(max_length=20, choices=GENDER_CHOICES)
    
    address = models.TextField()
    state = models.CharField(max_length=100)
    city = models.CharField(max_length=100)
    country = models.CharField(max_length=100)
    pincode = models.CharField(max_length=10)
    
    COURSE_CHOICES = [
        ('bca', 'BCA'),
        ('bsc_cs', 'B.Sc. Computer Science'),
        ('bsc_it', 'B.Sc. Information Technology'),
        ('btech_cse', 'B.Tech CSE'),
        ('mca', 'MCA'),
        ('msc_cs', 'M.Sc. Computer Science'),
        ('other', 'Other')
    ]
    course = models.CharField(max_length=20, choices=COURSE_CHOICES)
    college = models.CharField(max_length=200)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.name} - {self.email}"