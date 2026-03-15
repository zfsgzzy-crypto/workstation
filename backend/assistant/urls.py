from django.urls import path
from . import views

urlpatterns = [
    path('config/', views.LLMConfigView.as_view(), name='llm-config'),
]