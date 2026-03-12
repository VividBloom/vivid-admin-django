
from django.contrib.auth.backends import ModelBackend
from django.contrib.auth.models import Group, Permission

from .models import RoleProfile


class RBACBackend(ModelBackend):
    """
    Custom Authentication Backend to support Role Inheritance
    """
    def get_group_permissions(self, user_obj, obj=None):
        """
        Returns a set of permission strings the user has from their groups.
        Includes permissions from parent groups (Role Inheritance).
        """
        if not user_obj.is_active or user_obj.is_anonymous or obj is not None:
            return set()

        if not hasattr(user_obj, '_rbac_group_perm_cache'):
            # Fetch user's direct groups
            user_groups = list(user_obj.groups.all())
            
            all_group_ids = set()
            queue = user_groups
            visited_groups = set()
            
            while queue:
                group = queue.pop(0)
                if group.id in visited_groups:
                    continue
                visited_groups.add(group.id)
                all_group_ids.add(group.id)
                
                # Check for parent role
                try:
                    # Use hasattr check to avoid DoesNotExist exception if profile missing
                    if hasattr(group, 'profile') and group.profile.parent:
                        queue.append(group.profile.parent)
                except Exception:
                    pass
            
            # Fetch all permissions for these groups
            if all_group_ids:
                perms = Permission.objects.filter(group__id__in=all_group_ids).values_list(
                    'content_type__app_label', 'codename'
                ).distinct()
                user_obj._rbac_group_perm_cache = set([f"{ct}.{codename}" for ct, codename in perms])
            else:
                user_obj._rbac_group_perm_cache = set()

        return user_obj._rbac_group_perm_cache

    def get_all_permissions(self, user_obj, obj=None):
        if not user_obj.is_active or user_obj.is_anonymous or obj is not None:
            return set()
        if not hasattr(user_obj, '_rbac_perm_cache'):
            user_obj._rbac_perm_cache = {
                *self.get_user_permissions(user_obj),
                *self.get_group_permissions(user_obj),
            }
        return user_obj._rbac_perm_cache

    def has_perm(self, user_obj, perm, obj=None):
        return perm in self.get_all_permissions(user_obj, obj)
