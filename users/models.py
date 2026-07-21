from django.db import models
from django.contrib.auth.models import User
from django.db.models.signals import post_save
from django.dispatch import receiver


class Employee(models.Model):
    POSITION_CHOICES = [
        ('dev', 'Разработчик'),
        ('designer', 'Дизайнер'),
        ('manager', 'Менеджер'),
        ('hr', 'HR'),
        ('admin', 'Администратор'),
    ]

    DEPARTMENT_CHOICES = [
        ('it', 'IT'),
        ('hr', 'HR'),
        ('sales', 'Продажи'),
        ('marketing', 'Маркетинг'),
        ('finance', 'Финансы'),
    ]

    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='employee')
    position = models.CharField(max_length=50, choices=POSITION_CHOICES, default='dev')
    department = models.CharField(max_length=50, choices=DEPARTMENT_CHOICES, default='it')
    telegram_chat_id = models.CharField(max_length=100, blank=True, null=True)
    avatar = models.ImageField(upload_to='avatars/', blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.user.username


@receiver(post_save, sender=User)
def create_employee(sender, instance, created, **kwargs):
    if created:
        Employee.objects.create(user=instance)


@receiver(post_save, sender=User)
def save_employee(sender, instance, **kwargs):
    if hasattr(instance, 'employee'):
        instance.employee.save()