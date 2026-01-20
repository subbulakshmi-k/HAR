from django.contrib import admin
from .models import ActivityData, Feedback, HARFeedback, StudentFeedback, UserActivity

@admin.register(ActivityData)
class ActivityDataAdmin(admin.ModelAdmin):
    list_display = ('user', 'activity_type', 'confidence', 'timestamp')
    list_filter = ('activity_type', 'timestamp')
    search_fields = ('user__username', 'activity_type')
    readonly_fields = ('timestamp',)

@admin.register(Feedback)
class FeedbackAdmin(admin.ModelAdmin):
    list_display = ('subject', 'feedback_type', 'user', 'created_at', 'is_resolved')
    list_filter = ('feedback_type', 'is_resolved', 'created_at')
    search_fields = ('subject', 'message', 'user__username', 'email')
    readonly_fields = ('created_at',)
    list_editable = ('is_resolved',)

@admin.register(StudentFeedback)
class StudentFeedbackAdmin(admin.ModelAdmin):
    list_display = ('name', 'email', 'course', 'created_at')
    list_filter = ('course', 'created_at')
    search_fields = ('name', 'email', 'college')
    date_hierarchy = 'created_at'

@admin.register(HARFeedback)
class HARFeedbackAdmin(admin.ModelAdmin):
    list_display = ('user', 'created_at', 'user_experience', 'support_development', 'emergency_button_helpful', 'battery_handling')
    list_filter = (
        'user_experience',
        'emergency_button_helpful',
        'battery_handling',
        'sensors_effective',
        ('created_at', admin.DateFieldListFilter),
    )
    search_fields = (
        'user__username',
        'comments',
        'user__email',
    )
    date_hierarchy = 'created_at'
    readonly_fields = ('created_at',)
    list_per_page = 20
    ordering = ('-created_at',)
    fieldsets = (
        ('User Information', {
            'fields': ('user', 'created_at')
        }),
        ('User Experience', {
            'fields': (
                'user_experience',
                'emergency_button_helpful',
                'battery_handling',
                'real_world_performance',
            ),
            'classes': ('collapse',)
        }),
        ('Technical Assessment', {
            'fields': (
                'sensors_effective',
                'architecture_efficient',
                'model_interpretable',
                'requirements_feasible',
                'activities_achievable',
            ),
            'classes': ('collapse',)
        }),
        ('Support & Feedback', {
            'fields': (
                'support_development',
                'comments',
            ),
            'classes': ('collapse',)
        }),

    )
    
    def has_add_permission(self, request):
        # Disable adding feedback from admin, should only be added via the form
        return False

@admin.register(UserActivity)
class UserActivityAdmin(admin.ModelAdmin):
    list_display = ('user', 'activity_type', 'timestamp', 'ip_address')
    list_filter = ('activity_type', 'timestamp')
    search_fields = ('user__username', 'ip_address')
    readonly_fields = ('user', 'activity_type', 'ip_address', 'user_agent', 'timestamp', 'details')
    date_hierarchy = 'timestamp'
    
    def has_add_permission(self, request):
        return False
