from http import HTTPStatus

import pytest
from django.urls import reverse
from example.admin import ProjectDataset, ProjectDatasetModelAdmin
from example.models import Project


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


@pytest.mark.parametrize("page", ["3", "0", "-1"])
def test_datasets_missing_page_shows_first_page(
    admin_client, project_factory, monkeypatch, page
):
    monkeypatch.setattr(ProjectDatasetModelAdmin, "list_per_page", 2)
    projects = [project_factory(name=f"Match {number}") for number in range(3)]
    project_factory.create_batch(3, name="Other")

    response = admin_client.get(
        reverse("admin:example_user_change", args=[1]),
        {"project-q": "Match", "project-p": page},
    )

    assert response.status_code == HTTPStatus.OK
    cl = ProjectDataset(response.wsgi_request, None).cl
    assert cl.page_num == 1
    assert list(cl.result_list) == [projects[2], projects[1]]


def test_datasets_existing_page_is_kept(admin_client, project_factory, monkeypatch):
    monkeypatch.setattr(ProjectDatasetModelAdmin, "list_per_page", 2)
    projects = project_factory.create_batch(3)
    last_page = 2

    response = admin_client.get(
        reverse("admin:example_user_change", args=[1]), {"project-p": last_page}
    )

    assert response.status_code == HTTPStatus.OK
    cl = ProjectDataset(response.wsgi_request, None).cl
    assert cl.page_num == last_page
    assert list(cl.result_list) == [projects[0]]


def test_datasets_search_starts_from_first_page(admin_client, project_factory):
    project_factory()

    response = admin_client.get(
        reverse("admin:example_user_change", args=[1]),
        {"project-p": "1", "other-p": "2"},
    )

    content = response.content.decode()
    assert '<input type="hidden" name="project-p"' not in content
    assert '<input type="hidden" name="other-p" value="2">' in content
