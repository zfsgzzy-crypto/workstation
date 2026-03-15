from django.db import models
from django.contrib.auth.models import User

class LLMConfig(models.Model):
    """用户的大模型配置（API Key、模型等）"""
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='llm_config')
    api_key = models.TextField(blank=True, verbose_name='智谱API Key')
    model = models.CharField(max_length=50, blank=True, default='glm-4-flash', verbose_name='智谱模型')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.user.username} 的 LLM 配置"