from django.db import models
from django.contrib.auth.models import User


class NotificationLog(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='notifications')
    task_title = models.CharField(max_length=200)
    message = models.TextField()
    sent_at = models.DateTimeField(auto_now_add=True)
    is_success = models.BooleanField(default=True)
    error_text = models.TextField(blank=True, null=True)

    def __str__(self):
        return f"{self.user.username} - {self.task_title} - {self.sent_at}"
