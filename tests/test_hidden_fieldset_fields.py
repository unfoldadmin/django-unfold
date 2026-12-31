from html.parser import HTMLParser

import pytest
from django import forms
from example.admin import UserAdmin
from example.models import Post, User

from unfold.admin import StackedInline
from unfold.sites import UnfoldAdminSite


class FieldLines(HTMLParser):
    def __init__(self):
        super().__init__()
        self.lines = {}
        self.hidden_inputs = []

    def handle_starttag(self, tag, attrs):
        attributes = dict(attrs)
        classes = (attributes.get("class") or "").split()
        if tag == "div" and "field-line" in classes:
            for name in classes:
                if name.startswith("field-"):
                    self.lines.setdefault(name, []).append(classes)
        if tag == "input" and attributes.get("type") == "hidden":
            self.hidden_inputs.append(attributes.get("name") or "")


class HiddenFieldForm(forms.ModelForm):
    secret = forms.CharField(widget=forms.HiddenInput, required=False)

    class Meta:
        model = User
        fields = ["username", "first_name"]


@pytest.mark.django_db
@pytest.mark.parametrize("hide_ordering_field", [True, False])
def test_hidden_fieldset_fields(rf, user_factory, hide_ordering_field):
    class Inline(StackedInline):
        model = Post
        fields = ["title", "weight"]
        ordering_field = "weight"

    Inline.hide_ordering_field = hide_ordering_field

    class Admin(UserAdmin):
        form = HiddenFieldForm
        fieldsets = [
            (
                None,
                {"fields": ["username", ("first_name", "secret"), "last_login"]},
            )
        ]
        readonly_fields = ["last_login"]
        inlines = [Inline]

    user = user_factory(username="sample@example.com", is_superuser=True, is_staff=True)
    Post.objects.create(user=user, title="First post")
    request = rf.get("/")
    request.user = user

    response = Admin(User, UnfoldAdminSite()).changeform_view(
        request=request, object_id=str(user.pk)
    )
    parser = FieldLines()
    parser.feed(response.render().content.decode())

    assert "secret" in parser.hidden_inputs
    for name in ["field-username", "field-first_name", "field-title"]:
        assert parser.lines[name]
        assert all("hidden" not in classes for classes in parser.lines[name])

    assert parser.lines["field-secret"]
    assert all("hidden" in classes for classes in parser.lines["field-secret"])

    assert parser.lines["field-weight"]
    assert all(
        ("hidden" in classes) == hide_ordering_field
        for classes in parser.lines["field-weight"]
    )
