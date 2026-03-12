
import random


class PrimaryReplicaRouter:
    """
    读写分离路由器
    将读操作路由到从库，写操作路由到主库
    """
    def db_for_read(self, model, **hints):
        """
        Attempts to read from the replica.
        """
        return 'replica'

    def db_for_write(self, model, **hints):
        """
        Attempts to write to the primary.
        """
        return 'default'

    def allow_relation(self, obj1, obj2, **hints):
        """
        Relations between objects are allowed if both objects are
        in the primary/replica pool.
        """
        db_list = ('default', 'replica')
        if obj1._state.db in db_list and obj2._state.db in db_list:
            return True
        return None

    def allow_migrate(self, db, app_label, model_name=None, **hints):
        """
        Make sure the auth and contenttypes apps only appear in the
        'default' database.
        """
        return True
