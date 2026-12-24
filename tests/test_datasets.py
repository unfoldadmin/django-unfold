from http import HTTPStatus

import pytest
from django.contrib.admin.models import CHANGE, LogEntry
from django.contrib.contenttypes.models import ContentType
from django.db import connection
from django.test.utils import CaptureQueriesContext
from django.urls import reverse
from example.models import Project

from unfold.admin import ModelAdmin
from unfold.datasets import BaseDataset


def test_datasets_no_selected_items(admin_client):
    response = admin_client.post(
        reverse("admin:example_user_change", args=[1]),
        {
            "_dataset": "ProjectDataset",
        },
        follow=True,
    )

    assert response.status_code == HTTPStatus.OK
    assert (
        "Items must be selected in order to perform actions on them. No items have been changed."
        in response.content.decode()
    )


def test_datasets_no_dataset_found(admin_client, project_factory):
    project = project_factory(name="Test Project")

    response = admin_client.post(
        reverse("admin:example_user_change", args=[1]),
        {
            "_selected_action": [project.pk],
            "_dataset": "NonExistingDataset",
        },
        follow=True,
    )

    assert response.status_code == HTTPStatus.OK
    assert "Dataset not found. No action performed." in response.content.decode()


def test_datasets_success_action(admin_client, project_factory):
    project = project_factory(name="Test Project")

    response = admin_client.post(
        reverse("admin:example_user_change", args=[1]),
        {
            "_selected_action": [project.pk],
            "_dataset": "ProjectDataset",
            "action": "delete_selected",
        },
        follow=True,
    )

    assert response.status_code == HTTPStatus.OK


def test_datasets_delete_selected_confirmation(admin_client, project_factory):
    project1 = project_factory(name="Test Project")
    project2 = project_factory(name="Another Project")

    response = admin_client.post(
        reverse("admin:example_user_change", args=[1]),
        {
            "_selected_action": [project1.pk, project2.pk],
            "_dataset": "ProjectDataset",
            "action": "delete_selected",
        },
        follow=True,
    )

    assert response.status_code == HTTPStatus.OK
    content = response.content.decode()
    assert 'name="_dataset"' in content
    assert "ProjectDataset" in content
    assert project1.name in content
    assert project2.name in content

    response = admin_client.post(
        reverse("admin:example_user_change", args=[1]),
        {
            "_selected_action": [project1.pk, project2.pk],
            "_dataset": "ProjectDataset",
            "action": "delete_selected",
            "post": "yes",
        },
        follow=True,
    )

    assert response.status_code == HTTPStatus.OK
    assert Project.objects.all().count() == 0


@pytest.mark.django_db
@pytest.mark.parametrize("list_select_related", [["user"], True, False])
def test_datasets_list_select_related(admin_request, admin_user, list_select_related):
    class LogEntryDatasetAdmin(ModelAdmin):
        list_display = ["object_repr", "user"]

    LogEntryDatasetAdmin.list_select_related = list_select_related

    class LogEntryDataset(BaseDataset):
        model = LogEntry
        model_admin = LogEntryDatasetAdmin

    content_type = ContentType.objects.get_for_model(Project)
    LogEntry.objects.bulk_create(
        LogEntry(
            user=admin_user,
            content_type=content_type,
            object_id=str(i),
            object_repr=f"Entry {i}",
            action_flag=CHANGE,
        )
        for i in range(5)
    )

    changelist = LogEntryDataset(admin_request, {}).cl

    with CaptureQueriesContext(connection) as queries:
        users = [entry.user for entry in changelist.result_list]

    assert users == [admin_user] * 5
    assert len(queries) <= 1


@pytest.mark.django_db
def test_datasets_get_list_select_related(admin_request):
    class LogEntryDatasetAdmin(ModelAdmin):
        list_display = ["object_repr"]

        def get_list_select_related(self, request):
            return ["content_type"]

    class LogEntryDataset(BaseDataset):
        model = LogEntry
        model_admin = LogEntryDatasetAdmin

    changelist = LogEntryDataset(admin_request, {}).cl

    assert changelist.queryset.query.select_related == {"content_type": {}}
