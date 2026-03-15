from rest_framework import viewsets, permissions
from .models import Todo
from .serializers import TodoSerializer

class TodoViewSet(viewsets.ModelViewSet):
    serializer_class = TodoSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        # 返回当前用户的所有代办，并按日期排序
        return self.request.user.todos.all().order_by('date', 'time')

    def perform_create(self, serializer):
        serializer.save(user=self.request.user)