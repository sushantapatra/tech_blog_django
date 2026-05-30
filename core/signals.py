from django.db.models.signals import post_save, pre_save
from django.dispatch import receiver
from .request_local import get_current_request
import json

@receiver(pre_save)
def pre_save_handler(sender, instance, **kwargs):
    # Ignore AuditLog model itself
    if sender.__name__ == 'AuditLog':
        return
    if instance.pk:
        try:
            old_instance = sender.objects.get(pk=instance.pk)
            instance._old_instance = old_instance
        except sender.DoesNotExist:
            pass

@receiver(post_save)
def post_save_handler(sender, instance, created, **kwargs):
    if sender.__name__ == 'AuditLog' or not hasattr(instance, '_meta'):
        return
    request = get_current_request()
    user = request.user if request and request.user.is_authenticated else None

    if created:
        action = 'CREATE'
        changes = None
    else:
        old_instance = getattr(instance, '_old_instance', None)
        if old_instance and old_instance.deleted_at is None and instance.deleted_at is not None:
            action = 'DELETE'
        else:
            action = 'UPDATE'
        changes = None
        if old_instance:
            changed_fields = {}
            for field in instance._meta.fields:
                if field.name in ['updated_at', 'updated_by']:
                    continue
                old_val = getattr(old_instance, field.name)
                new_val = getattr(instance, field.name)
                if old_val != new_val:
                    changed_fields[field.name] = {'old': str(old_val), 'new': str(new_val)}
            changes = changed_fields if changed_fields else None

    # Lazy import to avoid early loading
    from core.models import AuditLog
    AuditLog.objects.create(
        user=user,
        action=action,
        model_name=sender.__name__,
        object_id=instance.pk,
        changes=changes,
        ip_address=request.META.get('REMOTE_ADDR') if request else None,
        user_agent=request.META.get('HTTP_USER_AGENT') if request else None,
    )