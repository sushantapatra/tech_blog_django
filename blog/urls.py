from django.urls import path
from . import views

urlpatterns = [
    # Categories
    path('categories/', views.CategoryListCreateView.as_view(), name='category-list'),
    path('categories/<int:pk>/', views.CategoryDetailView.as_view(), name='category-detail'),

    # Tags
    path('tags/', views.TagListCreateView.as_view(), name='tag-list'),
    path('tags/<int:pk>/', views.TagDetailView.as_view(), name='tag-detail'),

    # Posts
    path('posts/', views.PostListCreateView.as_view(), name='post-list'),
    path('posts/<slug:slug>/', views.PostDetailView.as_view(), name='post-detail'),
    path('posts/<slug:slug>/like/', views.PostLikeView.as_view(), name='post-like'),
    path('posts/<slug:slug>/bookmark/', views.PostBookmarkView.as_view(), name='post-bookmark'),
    path('posts/<slug:slug>/revisions/', views.PostRevisionListView.as_view(), name='post-revisions'),
    path('posts/<slug:slug>/revisions/<int:rev_id>/', views.PostRevisionDetailView.as_view(), name='post-revision-detail'),

    # Comments
    path('comments/', views.CommentListCreateView.as_view(), name='comment-list'),
    path('comments/<int:pk>/', views.CommentDetailView.as_view(), name='comment-detail'),

    # Media
    path('media/', views.MediaListCreateView.as_view(), name='media-list'),
    path('media/<int:pk>/', views.MediaDeleteView.as_view(), name='media-delete'),

    # Site Settings
    path('site-settings/', views.SiteSettingsView.as_view(), name='site-settings'),
]