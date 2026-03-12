from django.contrib.admin import helpers


class VInlineAdminFormSet(helpers.InlineAdminFormSet):
    """
    Custom InlineAdminFormSet that supports empty_form property for dynamic inlines.
    """
    @property
    def empty_form(self):
        form = self.formset.empty_form
        return helpers.InlineAdminForm(
            self.formset, form, self.fieldsets, self.prepopulated_fields,
            None, self.readonly_fields, model_admin=self.model_admin
        )
