from rest_framework import serializers
from .models import Category, Tag, Post, PostTags, Comment, Like, Bookmark, PostRevision
from core.models import Media, SiteSetting
from users.serializers import UserSerializer  # we'll use a slim user serializer

class CategorySerializer(serializers.ModelSerializer):
    children = serializers.SerializerMethodField()

    class Meta:
        model = Category
        fields = ['id', 'name', 'slug', 'description', 'parent', 'children', 'created_at']
        read_only_fields = ['id', 'created_at']

    def get_children(self, obj):
        return CategorySerializer(obj.children.all(), many=True).data

class TagSerializer(serializers.ModelSerializer):
    class Meta:
        model = Tag
        fields = ['id', 'name', 'slug', 'created_at']
        read_only_fields = ['id', 'created_at']

class PostListSerializer(serializers.ModelSerializer):
    author = serializers.StringRelatedField()
    category_name = serializers.CharField(source='category.name', read_only=True)
    tags = serializers.StringRelatedField(many=True)
    like_count = serializers.SerializerMethodField()
    comment_count = serializers.SerializerMethodField()

    class Meta:
        model = Post
        fields = ['id', 'title', 'slug', 'excerpt', 'featured_image', 'status',
                  'published_at', 'reading_time', 'author', 'category_name',
                  'tags', 'like_count', 'comment_count', 'created_at']

    def get_like_count(self, obj):
        return obj.likes.count()

    def get_comment_count(self, obj):
        return obj.comments.filter(is_approved=True).count()

class PostCreateUpdateSerializer(serializers.ModelSerializer):
    tags = serializers.ListField(child=serializers.CharField(), write_only=True, required=False)

    class Meta:
        model = Post
        fields = ['title', 'slug', 'content', 'raw_content', 'excerpt', 'featured_image',
                  'status', 'category', 'tags', 'meta_title', 'meta_description', 'og_image']
        # Note: slug can be auto-generated from title if not provided; we'll handle in create

    def create(self, validated_data):
        tags_data = validated_data.pop('tags', [])
        user = self.context['request'].user
        post = Post.objects.create(author=user, **validated_data)
        self._set_tags(post, tags_data)
        return post

    def update(self, instance, validated_data):
        tags_data = validated_data.pop('tags', None)
        for attr, value in validated_data.items():
            setattr(instance, attr, value)
        instance.save()
        if tags_data is not None:
            # clear and re-set tags
            instance.tags.clear()
            self._set_tags(instance, tags_data)
        return instance

    def _set_tags(self, post, tag_names):
        for name in tag_names:
            tag, _ = Tag.objects.get_or_create(name=name.strip())
            PostTags.objects.get_or_create(post=post, tag=tag)

class PostDetailSerializer(serializers.ModelSerializer):
    author = UserSerializer(read_only=True)
    category = CategorySerializer(read_only=True)
    tags = TagSerializer(many=True, read_only=True)
    like_count = serializers.IntegerField(source='likes.count', read_only=True)
    comment_count = serializers.SerializerMethodField()

    class Meta:
        model = Post
        fields = '__all__'  # careful with sensitive fields; we'll restrict later if needed

    def get_comment_count(self, obj):
        return obj.comments.filter(is_approved=True).count()

class CommentSerializer(serializers.ModelSerializer):
    user = UserSerializer(read_only=True)
    replies = serializers.SerializerMethodField()

    class Meta:
        model = Comment
        fields = ['id', 'post', 'user', 'parent', 'content', 'is_approved',
                  'created_at', 'replies']
        read_only_fields = ['user', 'is_approved', 'created_at']

    def get_replies(self, obj):
        return CommentSerializer(obj.replies.filter(is_approved=True), many=True).data

    def create(self, validated_data):
        validated_data['user'] = self.context['request'].user
        return super().create(validated_data)

class MediaSerializer(serializers.ModelSerializer):
    class Meta:
        model = Media
        fields = ['id', 'file', 'alt_text', 'uploaded_by', 'created_at']
        read_only_fields = ['uploaded_by', 'created_at']

    def create(self, validated_data):
        validated_data['uploaded_by'] = self.context['request'].user
        return super().create(validated_data)

class SiteSettingSerializer(serializers.ModelSerializer):
    class Meta:
        model = SiteSetting
        fields = ['id', 'key', 'value']


class PostRevisionSerializer(serializers.ModelSerializer):
    edited_by = serializers.StringRelatedField()

    class Meta:
        model = PostRevision
        fields = ['id', 'revision_number', 'title', 'content', 'excerpt', 'edited_by', 'created_at']