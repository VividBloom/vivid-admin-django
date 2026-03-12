
from django_filters.rest_framework import DjangoFilterBackend
from rest_framework import filters, permissions, viewsets

from .models import Article, Category, File, Tag
from .serializers import (ArticleSerializer, CategorySerializer,
                          FileSerializer, TagSerializer)


class ArticleViewSet(viewsets.ModelViewSet):
    queryset = Article.objects.all().select_related('author', 'category').prefetch_related('tags')
    serializer_class = ArticleSerializer
    permission_classes = [permissions.IsAuthenticatedOrReadOnly]
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = ['status', 'category', 'author']
    search_fields = ['title', 'summary', 'content']
    ordering_fields = ['created_time', 'views']

    def perform_create(self, serializer):
        serializer.save(author=self.request.user)

class CategoryViewSet(viewsets.ModelViewSet):
    queryset = Category.objects.all()
    serializer_class = CategorySerializer
    permission_classes = [permissions.IsAuthenticatedOrReadOnly]

class TagViewSet(viewsets.ModelViewSet):
    queryset = Tag.objects.all()
    serializer_class = TagSerializer
    permission_classes = [permissions.IsAuthenticatedOrReadOnly]

class FileViewSet(viewsets.ModelViewSet):
    queryset = File.objects.all().select_related('uploader')
    serializer_class = FileSerializer
    permission_classes = [permissions.IsAuthenticated]

    def perform_create(self, serializer):
        file_obj = self.request.data.get('file')
        # If using multipart/form-data, request.FILES should be used, but serializer handles validation.
        # The validated_data['file'] is the file object.
        file_obj = serializer.validated_data['file']
        serializer.save(
            uploader=self.request.user,
            name=file_obj.name,
            size=file_obj.size,
            mime_type=file_obj.content_type
        )
