from rest_framework import serializers
from django.contrib.auth.models import User
from .models import Project, Task, Comment


class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ['id', 'username', 'email']


class ProjectSerializer(serializers.ModelSerializer):
    manager = UserSerializer(read_only=True)
    manager_id = serializers.PrimaryKeyRelatedField(
        queryset=User.objects.all(), source='manager', write_only=True
    )

    class Meta:
        model = Project
        fields = ['id', 'name', 'description', 'manager', 'manager_id', 'team', 'start_date', 'end_date', 'created_at']
        read_only_fields = ['created_at']


class TaskSerializer(serializers.ModelSerializer):
    author = UserSerializer(read_only=True)
    assignee = UserSerializer(read_only=True)
    assignee_id = serializers.PrimaryKeyRelatedField(
        queryset=User.objects.all(), source='assignee', write_only=True, required=False, allow_null=True
    )
    project_id = serializers.PrimaryKeyRelatedField(
        queryset=Project.objects.all(), source='project', write_only=True
    )

    class Meta:
        model = Task
        fields = [
            'id', 'title', 'description', 'project_id',
            'assignee', 'assignee_id', 'author', 'status', 'priority',
            'deadline', 'created_at', 'updated_at'
        ]
        read_only_fields = ['created_at', 'updated_at', 'author']


class CommentSerializer(serializers.ModelSerializer):
    author = UserSerializer(read_only=True)
    task_id = serializers.PrimaryKeyRelatedField(
        queryset=Task.objects.all(), source='task', write_only=True
    )

    class Meta:
        model = Comment
        fields = ['id', 'task_id', 'author', 'text', 'created_at']
        read_only_fields = ['created_at']