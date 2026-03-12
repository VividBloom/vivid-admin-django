from django.contrib.auth import get_user_model
from django.contrib.auth.models import Group, Permission
from drf_spectacular.utils import extend_schema_field
from rest_framework import serializers
from rest_framework_simplejwt.serializers import TokenObtainPairSerializer

from .models import Menu, RoleProfile

User = get_user_model()

class PermissionSerializer(serializers.ModelSerializer):
    class Meta:
        model = Permission
        fields = ['id', 'name', 'codename', 'content_type']

class RoleProfileSerializer(serializers.ModelSerializer):
    class Meta:
        model = RoleProfile
        fields = ['parent', 'description']

class RoleSerializer(serializers.ModelSerializer):
    permissions = serializers.PrimaryKeyRelatedField(many=True, queryset=Permission.objects.all(), required=False)
    parent = serializers.PrimaryKeyRelatedField(source='profile.parent', queryset=Group.objects.all(), required=False, allow_null=True)
    description = serializers.CharField(source='profile.description', required=False, allow_blank=True)
    
    class Meta:
        model = Group
        fields = ['id', 'name', 'permissions', 'parent', 'description']

    def create(self, validated_data):
        profile_data = validated_data.pop('profile', {})
        permissions = validated_data.pop('permissions', [])
        group = super().create(validated_data)
        if permissions:
            group.permissions.set(permissions)
        
        # Create profile
        RoleProfile.objects.create(group=group, **profile_data)
        return group

    def update(self, instance, validated_data):
        profile_data = validated_data.pop('profile', {})
        permissions = validated_data.pop('permissions', None)
        group = super().update(instance, validated_data)
        
        if permissions is not None:
            group.permissions.set(permissions)
            
        # Update profile
        if hasattr(group, 'profile'):
            for attr, value in profile_data.items():
                setattr(group.profile, attr, value)
            group.profile.save()
        else:
            RoleProfile.objects.create(group=group, **profile_data)
            
        return group

class MenuSerializer(serializers.ModelSerializer):
    children = serializers.SerializerMethodField()
    permission_codename = serializers.CharField(source='permission.codename', read_only=True)

    class Meta:
        model = Menu
        fields = ['id', 'name', 'path', 'component', 'permission', 'permission_codename', 'parent', 'sort', 'icon', 'is_visible', 'children']

    @extend_schema_field(serializers.ListField(child=serializers.DictField()))
    def get_children(self, obj):
        # Filter children based on visibility and permission if request user is present
        children = obj.children.filter(is_visible=True).order_by('sort')
        request = self.context.get('request')
        
        if request and hasattr(request, 'user'):
            user = request.user
            # Filter by permission
            filtered_children = []
            for child in children:
                if not child.permission or user.has_perm(f"{child.permission.content_type.app_label}.{child.permission.codename}"):
                    filtered_children.append(child)
            return MenuSerializer(filtered_children, many=True, context=self.context).data
        
        return MenuSerializer(children, many=True, context=self.context).data

class UserSerializer(serializers.ModelSerializer):
    roles = serializers.PrimaryKeyRelatedField(source='groups', many=True, queryset=Group.objects.all(), required=False)
    role_names = serializers.SlugRelatedField(source='groups', many=True, read_only=True, slug_field='name')
    date_joined = serializers.DateTimeField(read_only=True)
    
    class Meta:
        model = User
        fields = ['id', 'username', 'email', 'phone', 'avatar', 'is_active', 'is_staff', 'roles', 'role_names', 'date_joined']
        extra_kwargs = {
            'password': {'write_only': True}
        }

    def create(self, validated_data):
        groups = validated_data.pop('groups', [])
        password = validated_data.pop('password', None)
        user = super().create(validated_data)
        if password:
            user.set_password(password)
            user.save()
        if groups:
            user.groups.set(groups)
        return user

    def update(self, instance, validated_data):
        groups = validated_data.pop('groups', None)
        password = validated_data.pop('password', None)
        user = super().update(instance, validated_data)
        if password:
            user.set_password(password)
            user.save()
        if groups is not None:
            user.groups.set(groups)
        return user

class MyTokenObtainPairSerializer(TokenObtainPairSerializer):
    @classmethod
    def get_token(cls, user):
        token = super().get_token(user)

        # Add custom claims
        token['username'] = user.username
        token['is_staff'] = user.is_staff
        return token
