from django.urls import path
from rest_framework_simplejwt.views import TokenObtainPairView, TokenRefreshView, TokenBlacklistView
from . import views

urlpatterns = [
    # Auth
    path('auth/register', views.RegisterView.as_view(), name='auth_register'),
    path('auth/login', TokenObtainPairView.as_view(), name='token_obtain_pair'),
    path('auth/token/refresh', TokenRefreshView.as_view(), name='token_refresh'),
    path('auth/logout', TokenBlacklistView.as_view(), name='token_blacklist'),
    path('auth/me', views.UserProfileView.as_view(), name='auth_me'),
    path('auth/change-password', views.ChangePasswordView.as_view(), name='auth_change_password'),

    # Users (admin)
    path('users', views.UserListCreateView.as_view(), name='user_list_create'),
    path('users/<int:pk>/', views.UserDetailView.as_view(), name='user_detail'),

    # Roles
    path('roles', views.RoleListCreateView.as_view(), name='role_list_create'),
    path('roles/<int:pk>/', views.RoleDetailView.as_view(), name='role_detail'),

    # Modules
    path('modules', views.ModuleListView.as_view(), name='module_list'),

    # Role Permissions
    path('role-permissions', views.RolePermissionListCreateView.as_view(), name='role_permission_list_create'),
]