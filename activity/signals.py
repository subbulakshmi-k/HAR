from django.contrib.auth.signals import user_logged_in, user_logged_out
from django.dispatch import receiver
from .models import UserActivity

@receiver(user_logged_in)
def on_user_logged_in(sender, request, user, **kwargs):
    """Log when a user logs in."""
    UserActivity.log_activity(
        user=user,
        activity_type='login',
        request=request
    )

@receiver(user_logged_out)
def on_user_logged_out(sender, request, user, **kwargs):
    """Log when a user logs out."""
    if user and user.is_authenticated:
        UserActivity.log_activity(
            user=user,
            activity_type='logout',
            request=request
        )
