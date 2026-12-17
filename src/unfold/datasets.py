from typing import Any

from django.contrib import admin
from django.contrib.admin import ModelAdmin
from django.db.models import Model
from django.http import HttpRequest
from django.template.loader import render_to_string
from django.utils.translation import gettext as _
from django.utils.translation import ngettext

from unfold.views import DatasetChangeList


class BaseDataset:
    tab = False
    title = None

    model = Model
    model_admin = ModelAdmin

    def __init__(
        self, request: HttpRequest, extra_context: dict[str, Any] | None
    ) -> None:
        self.request = request
        self.extra_context = extra_context

        self.model_admin_instance = self.model_admin(
            model=self.model, admin_site=admin.site
        )
        self.model_admin_instance.extra_context = self.extra_context  # type: ignore

    @property
    def contents(self) -> str:
        if self.model_admin_instance.get_actions(self.request):
            action_form = self.model_admin_instance.action_form(auto_id=False)
            action_form.fields[
                "action"
            ].choices = self.model_admin_instance.get_action_choices(self.request)  # ty: ignore[missing-attribute]
        else:
            action_form = None

        cl = self.cl
        selection_note_all = ngettext(
            "%(total_count)s selected", "All %(total_count)s selected", cl.result_count
        )

        return render_to_string(
            "unfold/helpers/dataset.html",
            request=self.request,
            context={
                "dataset": self,
                "id": self.id,
                "cl": cl,
                "tab": self.tab,
                "opts": self.model._meta,
                "action_form": action_form,
                "actions_selection_counter": True,
                "module_name": self.model_verbose_name,
                "selection_note": _("0 of %(cnt)s selected")
                % {"cnt": len(cl.result_list)},
                "selection_note_all": selection_note_all
                % {"total_count": cl.result_count},
            },
        )

    @property
    def cl(self) -> DatasetChangeList:
        list_display = self.model_admin_instance.get_list_display(self.request)
        list_display_links = self.model_admin_instance.get_list_display_links(
            self.request, list_display
        )
        list_per_page = self.model_admin_instance.list_per_page
        # Sorting is disabled for datasets
        # sortable_by = self.model_admin_instance.get_sortable_by(self.request)
        search_fields = self.model_admin_instance.get_search_fields(self.request)

        if self.model_admin_instance.get_actions(self.request):
            list_display = ["action_checkbox", *list_display]

        cl = DatasetChangeList(
            request=self.request,
            model=self.model,
            model_admin=self.model_admin_instance,
            list_display=list_display,
            list_display_links=list_display_links,
            list_filter=[],
            date_hierarchy=[],
            search_fields=search_fields,
            list_select_related=[],
            list_per_page=list_per_page,
            list_max_show_all=False,
            list_editable=[],
            sortable_by=[],
            search_help_text=[],
        )
        cl.formset = None

        return cl

    @property
    def id(self) -> str:
        return self.__class__.__name__

    @property
    def model_name(self) -> str:
        return str(self.model._meta.model_name)

    @property
    def model_verbose_name(self) -> str:
        return str(self.model._meta.verbose_name_plural)
