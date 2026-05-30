from django.db import models
from django.conf import settings
from core.models import AuditModel  # this import is fine because core.models doesn't import from blog

class Category(AuditModel):
    name = models.CharField(max_length=100, unique=True)
    slug = models.SlugField(max_length=120, unique=True)
    description = models.TextField(blank=True, null=True)
    parent = models.ForeignKey(
        'self',
        on_delete=models.PROTECT,
        null=True, blank=True,
        related_name='children'
    )

    class Meta:
        db_table = 'categories'
        verbose_name_plural = 'Categories'

    def __str__(self):
        return self.name


class Tag(AuditModel):
    name = models.CharField(max_length=100, unique=True)
    slug = models.SlugField(max_length=120, unique=True)

    class Meta:
        db_table = 'tags'

    def __str__(self):
        return self.name


class Post(AuditModel):
    STATUS_CHOICES = [
        ('draft', 'Draft'),
        ('published', 'Published'),
        ('archived', 'Archived'),
        ('scheduled', 'Scheduled'),
    ]

    title = models.CharField(max_length=255)
    slug = models.SlugField(max_length=270, unique=True)
    content = models.TextField()  # sanitized HTML
    raw_content = models.TextField(blank=True, null=True)
    excerpt = models.TextField(blank=True, null=True)
    featured_image = models.ImageField(upload_to='posts/featured/', null=True, blank=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='draft')
    published_at = models.DateTimeField(null=True, blank=True)
    scheduled_at = models.DateTimeField(null=True, blank=True)  # for v2
    reading_time = models.PositiveSmallIntegerField(default=0)
    meta_title = models.CharField(max_length=255, blank=True, null=True)
    meta_description = models.TextField(blank=True, null=True)
    og_image = models.ImageField(upload_to='posts/og/', null=True, blank=True)

    category = models.ForeignKey(Category, on_delete=models.PROTECT, related_name='posts')
    author = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT, related_name='posts')
    tags = models.ManyToManyField(Tag, through='PostTags', related_name='posts')

    class Meta:
        db_table = 'posts'
        indexes = [
            models.Index(fields=['status', 'published_at']),
            models.Index(fields=['author']),
            models.Index(fields=['slug']),
            models.Index(fields=['category']),
        ]

    def __str__(self):
        return self.title


class PostTags(AuditModel):
    post = models.ForeignKey(Post, on_delete=models.CASCADE)
    tag = models.ForeignKey(Tag, on_delete=models.CASCADE)

    class Meta:
        db_table = 'post_tags'
        unique_together = ('post', 'tag')

    def __str__(self):
        return f"{self.post.title} - {self.tag.name}"


class Comment(AuditModel):
    post = models.ForeignKey(Post, on_delete=models.CASCADE, related_name='comments')
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='comments')
    parent = models.ForeignKey('self', on_delete=models.CASCADE, null=True, blank=True, related_name='replies')
    content = models.TextField()
    is_approved = models.BooleanField(default=False)

    class Meta:
        db_table = 'comments'
        indexes = [
            models.Index(fields=['post', 'created_at']),
            models.Index(fields=['user']),
            models.Index(fields=['parent']),
        ]

    def __str__(self):
        return f"Comment by {self.user.email} on {self.post.title}"


class Like(AuditModel):
    post = models.ForeignKey(Post, on_delete=models.CASCADE, related_name='likes')
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='likes')
    reaction_type = models.CharField(max_length=20, default='like')

    class Meta:
        db_table = 'likes'
        unique_together = ('post', 'user')

    def __str__(self):
        return f"{self.user.email} liked {self.post.title}"


class Bookmark(AuditModel):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='bookmarks')
    post = models.ForeignKey(Post, on_delete=models.CASCADE, related_name='bookmarked_by')

    class Meta:
        db_table = 'bookmarks'
        unique_together = ('user', 'post')

    def __str__(self):
        return f"{self.user.email} bookmarked {self.post.title}"


class PostRevision(models.Model):
    post = models.ForeignKey(Post, on_delete=models.CASCADE, related_name='revisions')
    title = models.CharField(max_length=255)
    content = models.TextField()
    excerpt = models.TextField(blank=True, null=True)
    edited_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True)
    revision_number = models.PositiveIntegerField()
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'post_revisions'
        ordering = ['-revision_number']

    def __str__(self):
        return f"Revision #{self.revision_number} of {self.post.title}"