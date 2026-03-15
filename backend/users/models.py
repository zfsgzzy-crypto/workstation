from django.db import models
from django.contrib.auth.models import User

class Profile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='profile')
    nickname = models.CharField(max_length=50, blank=True, verbose_name='昵称')
    avatar = models.TextField(blank=True, verbose_name='头像URL') # 简单存储 URL，也可用 FileField
    bio = models.TextField(blank=True, verbose_name='个人简介')

    def __str__(self):
        return f'{self.user.username}的Profile'