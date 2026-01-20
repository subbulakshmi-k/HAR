from django.contrib import admin
from django.urls import path, include
from django.contrib.auth import views as auth_views

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', include(('activity.urls', 'activity'), namespace='activity')),  # Main app with namespace
    path('accounts/', include('django.contrib.auth.urls')),  # Built-in auth URLs
    path('accounts/', include('accounts.urls')),  # Custom accounts URLs
]
