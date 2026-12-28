import re
from html import unescape
from http import HTTPStatus

import pytest
from django.conf import settings
from django.test import override_settings
from django.urls import reverse

from unfold.settings import CONFIG_DEFAULTS

BACK_BUTTON = {
    **CONFIG_DEFAULTS,
    **getattr(settings, "UNFOLD", {}),
    "SHOW_BACK_BUTTON": True,
}
FILTERS = "tags__id__exact={}&tags__id__exact={}"


@pytest.fixture
def filtered(admin_client, admin_user, tag_factory):
    tags = tag_factory.create_batch(2)
    admin_user.tags.add(*tags)
    query = FILTERS.format(*(tag.pk for tag in tags))
    changelist = admin_client.get(
        reverse("admin:example_filteruser_changelist") + f"?{query}"
    )
    change_url = reverse("admin:example_filteruser_change", args=[admin_user.pk])
    link = re.search(rf'href="({change_url}[^"]*)"', changelist.content.decode())
    return query, unescape(link[1])


def _query(client, url):
    response = client.get(url, follow=True)
    assert response.status_code == HTTPStatus.OK
    return response.request["QUERY_STRING"]


def _form_data(response):
    form = response.context["adminform"].form
    data = {
        name: value for name, value in form.initial.items() if value not in (None, "")
    }
    data["date_joined_0"] = "2026-01-01"
    data["date_joined_1"] = "00:00"
    for formset in response.context["inline_admin_formsets"]:
        prefix = formset.formset.prefix
        data |= {f"{prefix}-TOTAL_FORMS": 0, f"{prefix}-INITIAL_FORMS": 0}
    return data


@override_settings(UNFOLD=BACK_BUTTON)
def test_back_button_keeps_repeated_filters(admin_client, filtered):
    query, change_url = filtered
    content = admin_client.get(change_url).content.decode()
    back = re.search(r'href="([^"]*)"[^>]*title="Go back"', content)
    assert _query(admin_client, unescape(back[1])) == query


def test_save_keeps_repeated_filters(admin_client, filtered):
    query, change_url = filtered
    data = _form_data(admin_client.get(change_url))
    for button in ({"_continue": "1"}, {}):
        response = admin_client.post(change_url, data | button)
        assert response.status_code == HTTPStatus.FOUND
        change_url = response["Location"]
    assert _query(admin_client, change_url) == query


def test_delete_keeps_repeated_filters(admin_client, filtered, user_factory):
    query, change_url = filtered
    victim = user_factory(username="victim")
    delete_url = reverse("admin:example_filteruser_delete", args=[victim.pk])
    response = admin_client.post(
        f"{delete_url}?{change_url.partition('?')[2]}", {"post": "yes"}
    )
    assert response.status_code == HTTPStatus.FOUND
    assert _query(admin_client, response["Location"]) == query


@override_settings(UNFOLD=BACK_BUTTON)
def test_single_filter_and_no_filter(admin_client, admin_user):
    changelist_url = reverse("admin:example_filteruser_changelist")
    change_url = reverse("admin:example_filteruser_change", args=[admin_user.pk])
    for query in ("", "is_active__exact=1"):
        changelist = admin_client.get(f"{changelist_url}?{query}")
        link = re.search(rf'href="({change_url}[^"]*)"', changelist.content.decode())
        content = admin_client.get(unescape(link[1])).content.decode()
        back = re.search(r'href="([^"]*)"[^>]*title="Go back"', content)
        assert _query(admin_client, unescape(back[1])) == query
