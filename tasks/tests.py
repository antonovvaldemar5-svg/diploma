import pytest
from django.contrib.auth.models import User, Group
from rest_framework.test import APIClient
from rest_framework_simplejwt.tokens import RefreshToken
from tasks.models import Project, Task
from datetime import date, timedelta

pytestmark = pytest.mark.django_db


@pytest.fixture
def api_client():
    return APIClient()


@pytest.fixture
def user():
    return User.objects.create_user(username='testuser', password='testpass123')


@pytest.fixture
def manager_user():
    user = User.objects.create_user(username='manager', password='testpass123')
    group, _ = Group.objects.get_or_create(name='Managers')
    user.groups.add(group)
    return user


@pytest.fixture
def auth_client(api_client, user):
    refresh = RefreshToken.for_user(user)
    api_client.credentials(HTTP_AUTHORIZATION=f'Bearer {refresh.access_token}')
    return api_client


@pytest.fixture
def manager_auth_client(api_client, manager_user):
    refresh = RefreshToken.for_user(manager_user)
    api_client.credentials(HTTP_AUTHORIZATION=f'Bearer {refresh.access_token}')
    return api_client


@pytest.fixture
def project(manager_user):
    return Project.objects.create(
        name='Test Project',
        description='Test Description',
        manager=manager_user,
        start_date=date.today(),
        end_date=date.today() + timedelta(days=30)
    )


def test_task_list_empty(auth_client):
    response = auth_client.get('/api/tasks/')
    assert response.status_code == 200


def test_task_create(auth_client, project, user):
    data = {
        'title': 'Test Task',
        'project_id': project.id,
        'assignee_id': user.id,
        'deadline': str(date.today() + timedelta(days=7))
    }
    response = auth_client.post('/api/tasks/', data)
    assert response.status_code == 201
    assert response.data['title'] == 'Test Task'


def test_task_list_unauthenticated(api_client):
    response = api_client.get('/api/tasks/')
    assert response.status_code == 401


def test_task_change_status(auth_client, project, user):
    task = Task.objects.create(
        title='Test Task',
        project=project,
        assignee=user,
        author=user,
        deadline=date.today() + timedelta(days=7)
    )
    response = auth_client.patch(f'/api/tasks/{task.id}/change_status/', {'status': 'in_progress'})
    assert response.status_code == 200
    assert response.data['status'] == 'in_progress'


def test_project_create(manager_auth_client, manager_user):
    data = {
        'name': 'New Project',
        'description': 'Description',
        'manager_id': manager_user.id,
        'start_date': str(date.today()),
        'end_date': str(date.today() + timedelta(days=30))
    }
    response = manager_auth_client.post('/api/projects/', data)
    assert response.status_code == 201