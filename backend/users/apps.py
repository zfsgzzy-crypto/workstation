from django.apps import AppConfig

class UsersConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'users'

    # 如果你需要信号，可以在 ready() 中导入
    # def ready(self):
    #     import users.signals