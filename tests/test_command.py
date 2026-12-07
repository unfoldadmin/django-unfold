from http import HTTPStatus

import pytest
from django.contrib.auth.models import Permission
from django.test import override_settings
from django.urls import reverse

from unfold.settings import CONFIG_DEFAULTS


@pytest.mark.django_db
def test_command_anonymous_unaccessible(client):
    response = client.get(reverse("admin:search"))
    assert response.status_code == HTTPStatus.FOUND


@pytest.mark.django_db
def test_command_authenticated_unaccessible(client, user_factory):
    user = user_factory(username="test", password="test")
    client.force_login(user)
    response = client.get(reverse("admin:search"))
    assert response.status_code == HTTPStatus.FOUND


@pytest.mark.django_db
def test_command_admin_accessible(admin_client):
    response = admin_client.get(reverse("admin:search"))
    assert response.status_code == HTTPStatus.OK


@pytest.mark.django_db
def test_command_search_empty(admin_client):
    response = admin_client.get(reverse("admin:search") + "?s=")
    assert response.status_code == HTTPStatus.OK


@pytest.mark.django_db
def test_command_search_non_existing_record(admin_client):
    response = admin_client.get(reverse("admin:search") + "?s=non-existing-record")
    assert response.status_code == HTTPStatus.OK
    assert "Nothing matched your search" in response.content.decode()


@override_settings(
    UNFOLD={
        **CONFIG_DEFAULTS,
        **{
            "COMMAND": {
                "search_models": True,
            }
        },
    }
)
@pytest.mark.django_db
def test_command_search_models(admin_client, tag_factory):
    tag_factory(name="test-tag")
    response = admin_client.get(reverse("admin:search") + "?s=test-tag")

    assert response.status_code == HTTPStatus.OK
    assert "test-tag" in response.content.decode()


@override_settings(
    UNFOLD={
        **CONFIG_DEFAULTS,
        **{
            "COMMAND": {
                "search_models": True,
            }
        },
    }
)
@pytest.mark.django_db
def test_command_search_model_without_permission(client, staff_user, tag_factory):
    client.force_login(staff_user)
    tag_factory(name="sample-test-tag")
    response = client.get(reverse("admin:search") + "?s=sample-test-tag")
    assert response.status_code == HTTPStatus.OK
    assert "sample-test-tag" not in response.content.decode()


@override_settings(
    UNFOLD={
        **CONFIG_DEFAULTS,
        **{
            "COMMAND": {
                "search_models": True,
            }
        },
    }
)
@pytest.mark.django_db
def test_command_search_model_with_permission(admin_client, staff_user, tag_factory):
    # Add view tags permission to staff user
    view_tag_permission = Permission.objects.get(codename="view_tag")
    staff_user.user_permissions.add(view_tag_permission)

    admin_client.force_login(staff_user)
    tag_factory(name="sample-test-tag-with-permission")
    response = admin_client.get(
        reverse("admin:search") + "?s=sample-test-tag-with-permission"
    )
    assert response.status_code == HTTPStatus.OK
    assert "sample-test-tag-with-permission" in response.content.decode()


@override_settings(
    UNFOLD={
        **CONFIG_DEFAULTS,
        **{
            "COMMAND": {
                "search_models": True,
            }
        },
    }
)
@pytest.mark.django_db
def test_command_search_model_only_add_permission(
    admin_client, staff_user, tag_factory
):
    add_tag_permission = Permission.objects.get(codename="add_tag")
    staff_user.user_permissions.add(add_tag_permission)

    admin_client.force_login(staff_user)
    tag_factory(name="sample-test-tag-with-add-permission")
    response = admin_client.get(
        reverse("admin:search") + "?s=sample-test-tag-with-add-permission"
    )
    assert response.status_code == HTTPStatus.OK
    assert "sample-test-tag-with-add-permission" not in response.content.decode()


@pytest.mark.django_db
@override_settings(
    CACHES={"default": {"BACKEND": "django.core.cache.backends.dummy.DummyCache"}}
)
def test_command_allowed_models(admin_client, admin_user, tag_factory):
    tag_factory(name="another-test-tag")

    with override_settings(
        UNFOLD={
            **CONFIG_DEFAULTS,
            **{
                "COMMAND": {
                    "search_models": False,
                }
            },
        }
    ):
        response = admin_client.get(reverse("admin:search") + "?s=another-test-tag")
        assert "another-test-tag" not in response.content.decode()

    with override_settings(
        UNFOLD={
            **CONFIG_DEFAULTS,
            **{
                "COMMAND": {
                    "search_models": True,
                }
            },
        }
    ):
        response = admin_client.get(reverse("admin:search") + "?s=another-test-tag")
        assert "another-test-tag" in response.content.decode()

    with override_settings(
        UNFOLD={
            **CONFIG_DEFAULTS,
            **{
                "COMMAND": {
                    "search_models": [],
                }
            },
        }
    ):
        response = admin_client.get(reverse("admin:search") + "?s=another-test-tag")
        assert "another-test-tag" not in response.content.decode()

    with override_settings(
        UNFOLD={
            **CONFIG_DEFAULTS,
            **{
                "COMMAND": {
                    "search_models": ["example.tag"],
                }
            },
        }
    ):
        response = admin_client.get(reverse("admin:search") + "?s=another-test-tag")
        assert "another-test-tag" in response.content.decode()
