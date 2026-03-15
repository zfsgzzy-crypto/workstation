from django.contrib import admin
from django.urls import path, include
from rest_framework_simplejwt.views import TokenRefreshView
from django.conf import settings
from django.conf.urls.static import static

urlpatterns = [
    path('admin/', admin.site.urls),
    path('api/users/', include('users.urls')),
    path('api/', include('notes.urls')),   # 新增笔记 API
    path('api/assistant/', include('assistant.urls')),
    path('api/token/refresh/', TokenRefreshView.as_view(), name='token_refresh'),
    path('api/todos/', include('todos.urls')),  # 新增待办事项 API
]+ static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)