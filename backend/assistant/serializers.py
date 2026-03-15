from rest_framework import serializers
from .models import LLMConfig

class LLMConfigSerializer(serializers.ModelSerializer):
    class Meta:
        model = LLMConfig
        fields = ['api_key', 'model']
        # 字段直接对应模型，无需额外处理