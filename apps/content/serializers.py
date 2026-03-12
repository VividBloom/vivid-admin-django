
from rest_framework import serializers

from .models import Article, Category, File, Tag


class CategorySerializer(serializers.ModelSerializer):
    class Meta:
        model = Category
        fields = '__all__'

class TagSerializer(serializers.ModelSerializer):
    class Meta:
        model = Tag
        fields = '__all__'

class ArticleSerializer(serializers.ModelSerializer):
    author_name = serializers.CharField(source='author.username', read_only=True)
    category_name = serializers.CharField(source='category.name', read_only=True)
    tags_list = serializers.SlugRelatedField(source='tags', many=True, slug_field='name', read_only=True)
    
    class Meta:
        model = Article
        fields = '__all__'
        read_only_fields = ['author', 'views', 'created_time', 'updated_time', 'created_by', 'updated_by']

class FileSerializer(serializers.ModelSerializer):
    uploader_name = serializers.CharField(source='uploader.username', read_only=True)
    
    class Meta:
        model = File
        fields = '__all__'
        read_only_fields = ['name', 'size', 'mime_type', 'uploader', 'created_time', 'updated_time', 'created_by', 'updated_by']
