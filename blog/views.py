from rest_framework import generics, permissions, status, viewsets, mixins
from rest_framework.decorators import action
from rest_framework.response import Response
from django.shortcuts import get_object_or_404
from core.permissions import HasModulePermission, IsAuthorOrAdmin
from .models import Category, Tag, Post, Comment, PostRevision
from core.models import Media, SiteSetting

from .serializers import (
    CategorySerializer, TagSerializer,
    PostListSerializer, PostCreateUpdateSerializer, PostDetailSerializer,
    CommentSerializer, MediaSerializer, SiteSettingSerializer,
    PostRevisionSerializer  # <-- add this
)


# ---------- Categories ----------
class CategoryListCreateView(generics.ListCreateAPIView):
    queryset = Category.objects.all()
    serializer_class = CategorySerializer

    def get_permissions(self):
        if self.request.method == 'GET':
            return [permissions.AllowAny()]  # public read
        return [permissions.IsAuthenticated(), HasModulePermission()]

    def check_permissions(self, request):
        if request.method != 'GET':
            self.module_code = 'categories'
            self.action_code = 'add' if request.method == 'POST' else 'view'
        super().check_permissions(request)

class CategoryDetailView(generics.RetrieveUpdateDestroyAPIView):
    queryset = Category.objects.all()
    serializer_class = CategorySerializer

    def get_permissions(self):
        if self.request.method == 'GET':
            return [permissions.AllowAny()]
        return [permissions.IsAuthenticated(), HasModulePermission()]

    def check_permissions(self, request):
        if request.method != 'GET':
            self.module_code = 'categories'
            self.action_code = {'PUT':'change','PATCH':'change','DELETE':'delete'}.get(request.method, 'view')
        super().check_permissions(request)

    def perform_destroy(self, instance):
        instance.soft_delete(user=self.request.user)

# ---------- Tags ----------
class TagListCreateView(generics.ListCreateAPIView):
    queryset = Tag.objects.all()
    serializer_class = TagSerializer

    def get_permissions(self):
        if self.request.method == 'GET':
            return [permissions.AllowAny()]
        return [permissions.IsAuthenticated(), HasModulePermission()]

    def check_permissions(self, request):
        if request.method != 'GET':
            self.module_code = 'tags'
            self.action_code = 'add' if request.method == 'POST' else 'view'
        super().check_permissions(request)

class TagDetailView(generics.RetrieveUpdateDestroyAPIView):
    queryset = Tag.objects.all()
    serializer_class = TagSerializer

    def get_permissions(self):
        if self.request.method == 'GET':
            return [permissions.AllowAny()]
        return [permissions.IsAuthenticated(), HasModulePermission()]

    def check_permissions(self, request):
        if request.method != 'GET':
            self.module_code = 'tags'
            self.action_code = {'PUT':'change','PATCH':'change','DELETE':'delete'}.get(request.method, 'view')
        super().check_permissions(request)

    def perform_destroy(self, instance):
        instance.soft_delete(user=self.request.user)

# ---------- Posts ----------
class PostListCreateView(generics.ListCreateAPIView):
    # For list, we show published posts to public; admin sees all
    def get_queryset(self):
        if self.request.user.is_authenticated and self.request.user.role in ['super_admin','admin','author']:
            return Post.objects.all().select_related('author','category').prefetch_related('tags')
        return Post.objects.filter(status='published').select_related('author','category').prefetch_related('tags')

    def get_serializer_class(self):
        if self.request.method == 'POST':
            return PostCreateUpdateSerializer
        return PostListSerializer

    def get_permissions(self):
        if self.request.method == 'GET':
            return [permissions.AllowAny()]  # public can see published
        return [permissions.IsAuthenticated(), HasModulePermission()]

    def check_permissions(self, request):
        if request.method == 'POST':
            self.module_code = 'posts'
            self.action_code = 'add'
        super().check_permissions(request)

class PostDetailView(generics.RetrieveUpdateDestroyAPIView):
    queryset = Post.objects.all()
    lookup_field = 'slug'

    def get_serializer_class(self):
        if self.request.method == 'GET':
            return PostDetailSerializer
        return PostCreateUpdateSerializer

    def get_permissions(self):
        if self.request.method == 'GET':
            return [permissions.AllowAny()]  # public, but we might restrict unpublished to author/admin
        return [permissions.IsAuthenticated(), HasModulePermission(), IsAuthorOrAdmin()]

    def check_permissions(self, request):
        if request.method != 'GET':
            self.module_code = 'posts'
            self.action_code = {'PUT':'change','PATCH':'change','DELETE':'delete'}.get(request.method, 'view')
        super().check_permissions(request)

    def perform_destroy(self, instance):
        instance.soft_delete(user=self.request.user)

    def retrieve(self, request, *args, **kwargs):
        instance = self.get_object()
        # if not published and user is not author/admin, deny
        if instance.status != 'published':
            if not request.user.is_authenticated or not (request.user == instance.author or request.user.role.code in ['super_admin','admin']):
                return Response(status=status.HTTP_404_NOT_FOUND)
        serializer = self.get_serializer(instance)
        return Response(serializer.data)

# ---------- Post Actions: Like, Bookmark ----------
class PostLikeView(generics.GenericAPIView):
    permission_classes = [permissions.IsAuthenticated]
    queryset = Post.objects.all()
    lookup_field = 'slug'

    def post(self, request, slug):
        post = get_object_or_404(Post, slug=slug, status='published')
        like, created = Like.objects.get_or_create(post=post, user=request.user)
        if not created:
            like.delete()  # toggle off
            return Response({'liked': False})
        return Response({'liked': True})

class PostBookmarkView(generics.GenericAPIView):
    permission_classes = [permissions.IsAuthenticated]
    queryset = Post.objects.all()
    lookup_field = 'slug'

    def post(self, request, slug):
        post = get_object_or_404(Post, slug=slug, status='published')
        bookmark, created = Bookmark.objects.get_or_create(post=post, user=request.user)
        if not created:
            bookmark.delete()
            return Response({'bookmarked': False})
        return Response({'bookmarked': True})

# ---------- Comments ----------
class CommentListCreateView(generics.ListCreateAPIView):
    serializer_class = CommentSerializer

    def get_queryset(self):
        # public sees approved; admin sees all
        if self.request.user.is_authenticated and self.request.user.role in ['super_admin','admin']:
            return Comment.objects.all()
        return Comment.objects.filter(is_approved=True)

    def get_permissions(self):
        if self.request.method == 'POST':
            return [permissions.IsAuthenticated()]
        return [permissions.AllowAny()]  # public read approved

    def perform_create(self, serializer):
        serializer.save(user=self.request.user)

class CommentDetailView(generics.RetrieveUpdateDestroyAPIView):
    queryset = Comment.objects.all()
    serializer_class = CommentSerializer

    def get_permissions(self):
        if self.request.method == 'GET':
            return [permissions.AllowAny()]
        return [permissions.IsAuthenticated(), HasModulePermission()]

    def check_permissions(self, request):
        if request.method != 'GET':
            self.module_code = 'comments'
            self.action_code = {'PUT':'change','PATCH':'change','DELETE':'delete'}.get(request.method, 'view')
        super().check_permissions(request)

    def perform_destroy(self, instance):
        instance.soft_delete(user=self.request.user)

# ---------- Post Revisions ----------
class PostRevisionListView(generics.ListAPIView):
    serializer_class = PostRevisionSerializer  # fix
    permission_classes = [permissions.IsAuthenticated, HasModulePermission]
    module_code = 'posts'
    action_code = 'view'

    def get_queryset(self):
        slug = self.kwargs['slug']
        post = get_object_or_404(Post, slug=slug)
        return PostRevision.objects.filter(post=post)

class PostRevisionDetailView(generics.RetrieveAPIView):
    serializer_class = PostRevisionSerializer  # fix
    permission_classes = [permissions.IsAuthenticated, HasModulePermission]
    module_code = 'posts'
    action_code = 'view'

    def get_object(self):
        post = get_object_or_404(Post, slug=self.kwargs['slug'])
        return get_object_or_404(PostRevision, post=post, pk=self.kwargs['rev_id'])


# ---------- Media ----------
class MediaListCreateView(generics.ListCreateAPIView):
    queryset = Media.objects.all()
    serializer_class = MediaSerializer
    permission_classes = [permissions.IsAuthenticated, HasModulePermission]
    module_code = 'media'

    def get_action_code(self):
        return 'view' if self.request.method == 'GET' else 'add'

    def check_permissions(self, request):
        self.action_code = self.get_action_code()
        super().check_permissions(request)

class MediaDeleteView(generics.DestroyAPIView):
    queryset = Media.objects.all()
    serializer_class = MediaSerializer
    permission_classes = [permissions.IsAuthenticated, HasModulePermission]
    module_code = 'media'
    action_code = 'delete'

    def perform_destroy(self, instance):
        instance.soft_delete(user=self.request.user)

# ---------- Site Settings ----------
class SiteSettingsView(generics.ListCreateAPIView):
    queryset = SiteSetting.objects.all()
    serializer_class = SiteSettingSerializer

    def get_permissions(self):
        if self.request.method == 'GET':
            return [permissions.AllowAny()]  # public can read some settings, but we'll restrict sensitive keys later
        return [permissions.IsAuthenticated(), HasModulePermission()]

    def check_permissions(self, request):
        if request.method != 'GET':
            self.module_code = 'site_settings'
            self.action_code = 'add' if request.method == 'POST' else 'change'
        super().check_permissions(request)

    def list(self, request):
        # Return key-value dict
        settings = SiteSetting.objects.all()
        data = {s.key: s.value for s in settings}
        return Response(data)