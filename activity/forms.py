from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth import get_user_model
from django.core.exceptions import ValidationError
from django.utils.translation import gettext_lazy as _
from .models import Feedback, HARFeedback, StudentFeedback

User = get_user_model()

class CustomUserCreationForm(UserCreationForm):
    email = forms.EmailField(
        label=_("Email"),
        max_length=254,
        widget=forms.EmailInput(attrs={'autocomplete': 'email', 'class': 'form-control'}),
        help_text=_("Required. Enter a valid email address.")
    )
    first_name = forms.CharField(
        label=_("First Name"),
        max_length=30,
        required=True,
        widget=forms.TextInput(attrs={'class': 'form-control'})
    )
    last_name = forms.CharField(
        label=_("Last Name"),
        max_length=30,
        required=True,
        widget=forms.TextInput(attrs={'class': 'form-control'})
    )

    class Meta:
        model = User
        fields = ("username", "email", "first_name", "last_name", "password1", "password2")
        widgets = {
            'username': forms.TextInput(attrs={'class': 'form-control'}),
        }
    
    def clean_email(self):
        email = self.cleaned_data.get('email')
        if User.objects.filter(email=email).exists():
            raise ValidationError(_("A user with that email already exists."))
        return email
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Update help text and labels for better UX
        self.fields['username'].help_text = _(
            'Required. 150 characters or fewer. Letters, digits and @/./+/-/_ only.'
        )
        self.fields['password1'].widget.attrs.update({'class': 'form-control'})
        self.fields['password2'].widget.attrs.update({'class': 'form-control'})


class HARFeedbackForm(forms.ModelForm):
    """Form for collecting feedback about the HAR system."""
    
    class Meta:
        model = HARFeedback
        fields = '__all__'
        exclude = ['user', 'created_at']
    
    USER_EXPERIENCE_CHOICES = [
        ('strongly_agree', 'Strongly Agree'),
        ('agree', 'Agree'),
        ('neutral', 'Neutral'),
        ('disagree', 'Disagree'),
        ('strongly_disagree', 'Strongly Disagree'),
    ]
    
    BOOLEAN_CHOICES = [
        ('yes', 'Yes'),
        ('no', 'No'),
        ('maybe', 'Maybe'),
    ]
    
    RATING_CHOICES = [
        (1, '1 - Very Poor'),
        (2, '2 - Poor'),
        (3, '3 - Average'),
        (4, '4 - Good'),
        (5, '5 - Excellent'),
    ]
    
    user_experience = forms.ChoiceField(
        label='The user interface is simple and friendly for caregivers.',
        choices=USER_EXPERIENCE_CHOICES,
        widget=forms.RadioSelect(attrs={'class': 'form-check-input'}),
        required=True,
        error_messages={
            'required': 'Please select an option for user experience.'
        }
    )
    
    emergency_button_helpful = forms.BooleanField(
        label='Having a manual emergency button and wearable devices are helpful for elderly people',
        required=False,
        widget=forms.CheckboxInput(attrs={'class': 'form-check-input'})
    )
    
    battery_handling = forms.ChoiceField(
        label='Battery life, connectivity, and comfort issues are sufficiently handled',
        choices=USER_EXPERIENCE_CHOICES,
        widget=forms.RadioSelect(attrs={'class': 'form-check-input'}),
        required=True,
        error_messages={
            'required': 'Please select an option for battery handling.'
        }
    )
    
    support_development = forms.IntegerField(
        label='I fully support the development of this HAR project',
        widget=forms.RadioSelect(choices=RATING_CHOICES, attrs={'class': 'form-check-input'}),
        required=True,
        error_messages={
            'required': 'Please rate your support for this project.'
        }
    )
    
    real_world_performance = forms.ChoiceField(
        label='The system is expected to work well in real-world conditions',
        choices=USER_EXPERIENCE_CHOICES,
        widget=forms.RadioSelect(attrs={'class': 'form-check-input'}),
        required=True,
        error_messages={
            'required': 'Please select an option for real-world performance.'
        }
    )
    
    activities_achievable = forms.ChoiceField(
        label='The selected list of activities for recognition is achievable (walking, sitting, falling down, running)',
        choices=USER_EXPERIENCE_CHOICES,
        widget=forms.RadioSelect(attrs={'class': 'form-check-input'}),
        required=True,
        error_messages={
            'required': 'Please select an option for activities achievement.'
        }
    )
    
    sensors_effective = forms.ChoiceField(
        label='The chosen sensors, including wearables, IMU, and camera, are effective for detection',
        choices=BOOLEAN_CHOICES,
        widget=forms.RadioSelect(attrs={'class': 'form-check-input'}),
        required=True,
        error_messages={
            'required': 'Please select an option for sensors effectiveness.'
        }
    )
    
    architecture_efficient = forms.ChoiceField(
        label='The proposed system architecture is efficient and realistic',
        choices=BOOLEAN_CHOICES,
        widget=forms.RadioSelect(attrs={'class': 'form-check-input'}),
        required=True,
        error_messages={
            'required': 'Please select an option for architecture efficiency.'
        }
    )
    
    model_interpretable = forms.ChoiceField(
        label='The model is interpretable enough for health-related applications',
        choices=BOOLEAN_CHOICES,
        widget=forms.RadioSelect(attrs={'class': 'form-check-input'}),
        required=True,
        error_messages={
            'required': 'Please select an option for model interpretability.'
        }
    )
    
    requirements_feasible = forms.ChoiceField(
        label='The system requirements for elderly HAR are technically feasible',
        choices=USER_EXPERIENCE_CHOICES,
        widget=forms.RadioSelect(attrs={'class': 'form-check-input'}),
        required=True,
        error_messages={
            'required': 'Please select an option for requirements feasibility.'
        }
    )
    
    comments = forms.CharField(
        label='Additional comments',
        widget=forms.Textarea(attrs={
            'class': 'form-control',
            'rows': 4,
            'placeholder': 'Any additional feedback or suggestions...'
        }),
        required=False
    )
    
    ROLE_CHOICES = [
        ('customer', 'Customer / User'),
        ('employee', 'Employee / Internal Team Member'),
        ('partner', 'Partner / Vendor'),
        ('other', 'Other'),
    ]

    role = forms.ChoiceField(
        label='Help us understand who is providing the feedback.',
        choices=ROLE_CHOICES,
        widget=forms.Select(attrs={'class': 'form-select'}),
        required=False
    )

    comments = forms.CharField(
        label='Additional Comments or Suggestions',
        widget=forms.Textarea(attrs={'class': 'form-control', 'rows': 4}),
        required=False
    )
    
    class Meta:
        from .models import HARFeedback
        model = HARFeedback
        fields = [
            'user_experience', 'emergency_button_helpful', 'battery_handling',
            'support_development', 'real_world_performance', 'activities_achievable',
            'sensors_effective', 'architecture_efficient', 'model_interpretable',
            'requirements_feasible', 'comments', 'role'
        ]
    
    def save(self, commit=True):
        instance = super().save(commit=False)
        if self.user and self.user.is_authenticated:
            instance.user = self.user
        if commit:
            instance.save()
        return instance
    
    def __init__(self, *args, **kwargs):
        self.user = kwargs.pop('user', None)
        super().__init__(*args, **kwargs)

class FeedbackForm(forms.ModelForm):
    """Form for collecting general feedback from users."""
    
    class Meta:
        model = Feedback
        fields = ['feedback_type', 'subject', 'message', 'email']
        widgets = {
            'feedback_type': forms.Select(attrs={
                'class': 'form-select',
                'required': 'required',
            }),
            'subject': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Enter a brief summary of your feedback',
                'required': 'required',
            }),
            'message': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 5,
                'placeholder': 'Please provide detailed feedback...',
                'required': 'required',
            }),
            'email': forms.EmailInput(attrs={
                'class': 'form-control',
                'placeholder': 'your@email.com',
            }),
        }
        labels = {
            'feedback_type': 'Type of Feedback',
            'subject': 'Subject',
            'message': 'Your Feedback',
            'email': 'Your Email (optional)',
        }
        help_texts = {
            'email': 'Required if you are not logged in',
        }

    def __init__(self, *args, **kwargs):
        self.user = kwargs.pop('user', None)
        super().__init__(*args, **kwargs)
        
        # If user is authenticated, remove email field as we'll use their account email
        if self.user and self.user.is_authenticated:
            del self.fields['email']
            self.fields['feedback_type'].widget.attrs['class'] = 'form-select form-select-lg'
        else:
            self.fields['email'].required = True

    def clean(self):
        cleaned_data = super().clean()
        if not self.user and not cleaned_data.get('email'):
            raise forms.ValidationError({
                'email': 'Email is required for anonymous feedback.'
            })
        return cleaned_data


class StudentFeedbackForm(forms.ModelForm):
    class Meta:
        model = StudentFeedback
        fields = '__all__'
        widgets = {
            'name': forms.TextInput(attrs={'class': 'form-control'}),
            'email': forms.EmailInput(attrs={'class': 'form-control'}),
            'phone': forms.TextInput(attrs={'class': 'form-control'}),
            'age': forms.NumberInput(attrs={'class': 'form-control'}),
            'gender': forms.RadioSelect(attrs={'class': 'form-check-input'}),
            'address': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
            'city': forms.TextInput(attrs={'class': 'form-control'}),
            'state': forms.TextInput(attrs={'class': 'form-control'}),
            'country': forms.TextInput(attrs={'class': 'form-control'}),
            'pincode': forms.TextInput(attrs={'class': 'form-control'}),
            'state': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Enter your state'}),
            'city': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Enter your city'}),
            'country': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Enter your country'}),
            'pincode': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Enter pincode'}),
            'course': forms.RadioSelect(attrs={'class': 'form-check-input'}),
            'college': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Enter your college name'}),
        }
        labels = {
            'name': 'Name',
            'email': 'Email',
            'phone': 'Phone Number',
            'age': 'Age',
            'gender': 'Gender',
            'address': 'Address',
            'state': 'State',
            'city': 'City',
            'country': 'Country',
            'pincode': 'Pincode',
            'course': 'Course',
            'college': 'College/University Name',
        }
