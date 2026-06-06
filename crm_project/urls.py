from django.contrib import admin
from django.urls import path, include

urlpatterns = [
    path('admin/', admin.site.urls),
    path('accounts/', include('django.contrib.auth.urls')),   # добавляем стандартные URL для логина/логаута
    path('', include('crm.urls')),
]