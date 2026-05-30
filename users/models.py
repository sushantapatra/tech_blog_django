from django.db import models
from django.contrib.auth.models import AbstractBaseUser, BaseUserManager, PermissionsMixin
from core.models import AuditModel

class UserManager(BaseUserManager):
    def create_user(self, email, password=None, **extra_fields):
        if not email:
            raise ValueError('Email is required')
        email = self.normalize_email(email)
        user = self.model(email=email, **extra_fields)
        user.set_password(password)
        user.save(using=self._db)
        return user

    def create_superuser(self, email, password=None, **extra_fields):
        extra_fields.setdefault('is_staff', True)
        extra_fields.setdefault('is_superuser', True)
        extra_fields.setdefault('is_active', True)

        # Super admin role assign karna (role creation ke baad handle karenge)
        return self.create_user(email, password, **extra_fields)

class User(AuditModel, AbstractBaseUser, PermissionsMixin):
    email = models.EmailField(unique=True, max_length=255)
    username = models.CharField(max_length=150, unique=True, null=True, blank=True)
    first_name = models.CharField(max_length=150, blank=True)
    last_name = models.CharField(max_length=150, blank=True)
    profile_pic = models.ImageField(upload_to='profile_pics/', null=True, blank=True)
    bio = models.TextField(blank=True)
    role = models.ForeignKey(
        'Role',
        on_delete=models.PROTECT,
        null=True, blank=True,  # Initially null, assign after role creation
        related_name='users'
    )
    is_active = models.BooleanField(default=True)
    is_staff = models.BooleanField(default=False)  # Required for Django admin access
    # last_login automatically handled

    objects = UserManager()

    USERNAME_FIELD = 'email'
    REQUIRED_FIELDS = []  # email and password are required by default

    class Meta:
        db_table = 'users'
        verbose_name = 'User'
        verbose_name_plural = 'Users'

    def __str__(self):
        return self.email


class Role(AuditModel):
    name = models.CharField(max_length=80, unique=True)
    code = models.CharField(max_length=20, unique=True)  # super_admin, admin, author, reader

    class Meta:
        db_table = 'roles'

    def __str__(self):
        return self.name

class Module(AuditModel):
    name = models.CharField(max_length=100, unique=True)  # Posts, Tags, Comments
    code = models.CharField(max_length=50, unique=True)   # posts, tags, comments
    icon = models.CharField(max_length=50, blank=True, null=True)
    order = models.IntegerField(default=0)

    class Meta:
        db_table = 'modules'

    def __str__(self):
        return self.name

class Action(AuditModel):
    name = models.CharField(max_length=50, unique=True)
    code = models.CharField(max_length=20, unique=True)  # view, add, change, delete

    class Meta:
        db_table = 'actions'

    def __str__(self):
        return self.name

class RolePermission(AuditModel):
    role = models.ForeignKey(Role, on_delete=models.CASCADE, related_name='role_permissions')
    module = models.ForeignKey(Module, on_delete=models.CASCADE)
    action = models.ForeignKey(Action, on_delete=models.CASCADE)

    class Meta:
        db_table = 'role_permissions'
        unique_together = ('role', 'module', 'action')

    def __str__(self):
        return f"{self.role.code} - {self.module.code} - {self.action.code}"