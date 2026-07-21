from celery import shared_task
from django.contrib.auth.models import User
from datetime import date
import requests
from django.conf import settings
from .models import NotificationLog
from tasks.models import Task


@shared_task
def send_daily_reminders():
    today = date.today()
    tasks = Task.objects.filter(deadline=today, status__in=['new', 'in_progress'])
    bot_token = settings.TELEGRAM_BOT_TOKEN

    if not bot_token:
        return "TELEGRAM_BOT_TOKEN not set"

    for task in tasks:
        if not task.assignee:
            continue

        chat_id = None
        if hasattr(task.assignee, 'employee') and task.assignee.employee.telegram_chat_id:
            chat_id = task.assignee.employee.telegram_chat_id

        if not chat_id:
            continue

        message = f" Напоминание! Задача '{task.title}' должна быть выполнена сегодня!"
        url = f"https://api.telegram.org/bot{bot_token}/sendMessage"

        try:
            response = requests.post(url, json={'chat_id': chat_id, 'text': message}, timeout=10)
            is_success = response.status_code == 200
            error_text = None if is_success else response.text
        except Exception as e:
            is_success = False
            error_text = str(e)

        NotificationLog.objects.create(
            user=task.assignee,
            task_title=task.title,
            message=message,
            is_success=is_success,
            error_text=error_text
        )

    return f"Sent {tasks.count()} reminders"