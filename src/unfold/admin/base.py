from functools import update_wrapper
from typing import TYPE_CHECKING, Any, TypedDict

from django import forms
from django.contrib import messages
from django.contrib.admin import ModelAdmin as BaseModelAdmin
from django.contrib.admin import StackedInline as BaseStackedInline
from django.contrib.admin import TabularInline as BaseTabularInline
from django.contrib.admin import display, helpers
from django.contrib.admin.options import InlineModelAdmin
from django.contrib.admin.views.main import ERROR_FLAG
from django.contrib.contenttypes.admin import (
    GenericStackedInline as BaseGenericStackedInline,
)
from django.contrib.contenttypes.admin import (
    GenericTabularInline as BaseGenericTabularInline,
)
from django.db.models import Model
from django.forms import Media
from django.http import HttpRequest, HttpResponse, HttpResponseRedirect
from django.urls import URLPattern, path
from django.utils.http import urlencode
from django.utils.safestring import SafeString, mark_safe
from django.utils.translation import gettext_lazy as _
from django.views import View
from django.views.decorators.clickjacking import xframe_options_sameorigin

from unfold.admin.mixins import (
    ActionModelAdminMixin,
    DatasetModelAdminMixin,
    FormFieldModelAdminMixin,
    NestedInlinesModelAdminMixin,
)
from unfold.checks import UnfoldModelAdminChecks
from unfold.forms import (
    ActionForm,
    PaginationGenericInlineFormSet,
    PaginationInlineFormSet,
)
from unfold.overrides import FORMFIELD_OVERRIDES_INLINE
from unfold.views import ChangeList
from unfold.widgets import UnfoldBooleanWidget

if TYPE_CHECKING:
    from django_stubs_ext import StrOrPromise

checkbox = UnfoldBooleanWidget(
    {
        "class": "action-select",
        "aria-label": _("Select record"),
    },
    lambda value: False,
)


class ListFilterOptionsItem(TypedDict):
    label: "StrOrPromise | None"
    horizontal: bool | None


class ModelAdmin(
    FormFieldModelAdminMixin,
    ActionModelAdminMixin,
    DatasetModelAdminMixin,
    NestedInlinesModelAdminMixin,
    BaseModelAdmin,
):
    action_form = ActionForm
    custom_urls = ()
    ordering_field = None
    hide_ordering_field = False
    list_filter_submit = False
    list_filter_sheet = True
    list_filter_options: dict[str, ListFilterOptionsItem] = {}
    list_fullwidth = False
    list_disable_select_all = False
    list_before_template = None
    list_after_template = None
    change_form_before_template = None
    change_form_after_template = None
    change_form_outer_before_template = None
    change_form_outer_after_template = None
    show_add_link = True
    readonly_preprocess_fields = {}
    warn_unsaved_form = False
    checks_class = UnfoldModelAdminChecks

    @property
    def media(self) -> Media:
        media = super().media

        if hasattr(self, "nested_formset_media"):
            media += self.nested_formset_media

        if not hasattr(self, "request"):
            return media

        for filter in self.get_list_filter(self.request):
            if (
                isinstance(filter, tuple | list)
                and hasattr(filter[1], "form_class")
                and hasattr(filter[1].form_class, "Media")
            ):
                media += forms.Media(filter[1].form_class.Media)  # ty: ignore[invalid-argument-type]
            elif hasattr(filter, "form_class") and hasattr(filter.form_class, "Media"):
                media += forms.Media(filter.form_class.Media)  # ty: ignore[invalid-argument-type]

        return media

    def get_preserved_filters(self, request: HttpRequest) -> str:
        """
        Django's `add_preserved_filters` unpacks the filters on the way back to the
        changelist and keeps only the last value of a repeated parameter. Packed
        twice, they arrive intact and `changelist_view` unpacks them.
        """
        filters = super().get_preserved_filters(request)

        if filters and "_changelist_filters" not in request.GET:
            return urlencode({"_changelist_filters": filters})

        return filters

    @xframe_options_sameorigin
    def changelist_view(
        self, request: HttpRequest, extra_context: dict[str, Any] | None = None
    ) -> HttpResponse:
        if filters := request.GET.get("_changelist_filters"):
            return HttpResponseRedirect(f"{request.path}?{filters}")

        self.request = request

        if request.GET.get(ERROR_FLAG) == "1":
            messages.warning(request, _("Invalid filter has been entered."))

        if self.ordering_field and self.ordering_field not in self.list_editable:
            list_editable = list(getattr(self, "list_editable", []))
            list_editable.append(self.ordering_field)
            self.list_editable = list_editable  # ty: ignore[invalid-attribute-access]

        return super().changelist_view(request, extra_context)

    @xframe_options_sameorigin
    def changeform_view(
        self,
        request: HttpRequest,
        object_id: str | None = None,
        form_url: str = "",
        extra_context: dict[str, Any] | None = None,
    ) -> HttpResponse:
        from unfold.forms import AdminForm, Fieldline

        helpers.AdminForm = AdminForm  # ty: ignore[invalid-assignment]
        helpers.Fieldline = Fieldline  # ty: ignore[invalid-assignment]

        response = super().changeform_view(request, object_id, form_url, extra_context)

        if self._show_ui_warnings(request):
            self._display_autocomplete_fields_warnings(request)

        return response

    def get_list_display(self, request: HttpRequest) -> list | tuple:
        list_display = super().get_list_display(request)

        if self.ordering_field and self.ordering_field not in list_display:
            if isinstance(list_display, tuple):
                list_display = (*list_display, self.ordering_field)
            elif isinstance(list_display, list):
                list_display.append(self.ordering_field)

        return list_display

    def get_custom_urls(self) -> tuple[tuple[str, str, View], ...]:
        """
        Method to get custom views for ModelAdmin with their urls

        Format of custom_urls item:
            ("path_to_view", "name_of_view", view_itself)
        """
        return () if self.custom_urls is None else self.custom_urls

    def get_urls(self) -> list[URLPattern]:
        urls = super().get_urls()

        def wrap(view):
            def wrapper(*args, **kwargs):
                return self.admin_site.admin_view(view)(*args, **kwargs)

            wrapper.model_admin = self  # ty: ignore[missing-attribute]
            return update_wrapper(wrapper, view)

        custom_urls = [
            self._path_from_custom_url(custom_url)
            for custom_url in self.get_custom_urls()
        ]

        actions_list_urls = [
            path(
                f"{action.path.removesuffix('/')}/",
                wrap(action.method),
                name=action.action_name,
            )
            for action in self._get_base_actions_list()
        ]

        action_detail_urls = [
            path(
                f"<path:object_id>/{action.path.removesuffix('/')}/",
                wrap(action.method),
                name=action.action_name,
            )
            for action in self._get_base_actions_detail()
        ]

        action_row_urls = [
            path(
                f"<path:object_id>/{action.path.removesuffix('/')}/",
                wrap(action.method),
                name=action.action_name,
            )
            for action in self._get_base_actions_row()
        ]

        return (
            custom_urls
            + action_row_urls
            + actions_list_urls
            + action_detail_urls
            + urls
        )

    def _path_from_custom_url(self, custom_url: tuple[str, str, View]) -> URLPattern:
        return path(
            custom_url[0],
            self.admin_site.admin_view(custom_url[2]),  # ty: ignore[invalid-argument-type]
            {"model_admin": self},
            name=custom_url[1],
        )

    @display(description=mark_safe(checkbox.render("action_toggle_all", 1)))
    def action_checkbox(self, obj: Model) -> SafeString:
        return checkbox.render(helpers.ACTION_CHECKBOX_NAME, str(obj.pk))

    def get_changelist(self, request: HttpRequest, **kwargs: Any) -> type[ChangeList]:
        return ChangeList

    def get_formset_kwargs(
        self, request: HttpRequest, obj: Model, inline: InlineModelAdmin, prefix: str
    ) -> dict[str, Any]:
        formset_kwargs = super().get_formset_kwargs(request, obj, inline, prefix)

        if hasattr(inline, "per_page") and inline.per_page:
            formset_kwargs["request"] = request
            formset_kwargs["per_page"] = inline.per_page

        if hasattr(inline, "show_count") and inline.show_count:
            if hasattr(inline, "get_count") and callable(inline.get_count):
                formset_kwargs["count"] = inline.get_count(request, obj)

            if hasattr(inline, "get_count_variant") and callable(
                inline.get_count_variant
            ):
                formset_kwargs["count_variant"] = inline.get_count_variant(request, obj)

        return formset_kwargs


class BaseInlineMixin:
    formfield_overrides = FORMFIELD_OVERRIDES_INLINE
    readonly_preprocess_fields = {}
    ordering_field = None
    per_page = None
    show_count = False
    show_title = True
    hide_ordering_field = False  # TODO: rename to show_ordering_field
    collapsible = False
    tab = False


class TabularInline(BaseInlineMixin, FormFieldModelAdminMixin, BaseTabularInline):
    formset = PaginationInlineFormSet


class StackedInline(BaseInlineMixin, FormFieldModelAdminMixin, BaseStackedInline):
    formset = PaginationInlineFormSet


class GenericStackedInline(
    BaseInlineMixin, FormFieldModelAdminMixin, BaseGenericStackedInline
):
    formset = PaginationGenericInlineFormSet


class GenericTabularInline(
    BaseInlineMixin, FormFieldModelAdminMixin, BaseGenericTabularInline
):
    formset = PaginationGenericInlineFormSet
