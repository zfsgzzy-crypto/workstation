from rest_framework import generics, permissions
from .models import LLMConfig
from .serializers import LLMConfigSerializer

class LLMConfigView(generics.RetrieveUpdateAPIView):
    """获取/更新当前用户的 LLM 配置"""
    serializer_class = LLMConfigSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_object(self):
        # 自动获取或创建配置记录
        obj, created = LLMConfig.objects.get_or_create(user=self.request.user)
        return obj