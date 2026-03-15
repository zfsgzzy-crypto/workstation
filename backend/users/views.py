from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from rest_framework_simplejwt.tokens import RefreshToken
from django.contrib.auth import authenticate
from django.contrib.auth.models import User
from django.views.decorators.csrf import csrf_exempt
from django.utils.decorators import method_decorator
from rest_framework import generics, permissions, status
from .models import Profile
from .serializers import ProfileSerializer, ChangePasswordSerializer

@method_decorator(csrf_exempt, name='dispatch')
class LoginView(APIView):
    permission_classes = []  # 登录接口不需要认证
    
    def post(self, request):
        username = request.data.get('username')
        password = request.data.get('password')
        
        # 验证用户
        user = authenticate(username=username, password=password)
        
        if user:
            # 生成 JWT token
            refresh = RefreshToken.for_user(user)
            return Response({
                'access_token': str(refresh.access_token),
                'refresh_token': str(refresh),
                'token_type': 'bearer',
                'user_id': user.id,
                'username': user.username
            })
        else:
            return Response(
                {'detail': '用户名或密码错误'}, 
                status=status.HTTP_401_UNAUTHORIZED
            )

# 注册视图（可选）
class RegisterView(APIView):
    permission_classes = []
    
    def post(self, request):
        username = request.data.get('username')
        password = request.data.get('password')
        email = request.data.get('email', '')
        
        if User.objects.filter(username=username).exists():
            return Response(
                {'detail': '用户名已存在'}, 
                status=status.HTTP_400_BAD_REQUEST
            )
        
        user = User.objects.create_user(
            username=username, 
            password=password, 
            email=email
        )
        return Response(
            {'message': '用户创建成功', 'user_id': user.id}, 
            status=status.HTTP_201_CREATED
        )
        
class ProfileView(generics.RetrieveUpdateAPIView):
    """获取/更新当前用户资料"""
    serializer_class = ProfileSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_object(self):
        profile, created = Profile.objects.get_or_create(user=self.request.user)
        return profile

class ChangePasswordView(generics.GenericAPIView):
    """修改密码"""
    serializer_class = ChangePasswordSerializer
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = request.user
        user.set_password(serializer.validated_data['new_password'])
        user.save()
        return Response({'detail': '密码修改成功'}, status=status.HTTP_200_OK)