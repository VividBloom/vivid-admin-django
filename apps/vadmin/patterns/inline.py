from functools import partial

from django import forms
from django.contrib import admin
from django.contrib.admin.options import InlineModelAdmin
from django.forms.formsets import DELETION_FIELD_NAME


class VInlineModelAdmin(InlineModelAdmin):
    """
    Base class for VAdmin inline models.
    """
    def get_formset(self, request, obj=None, **kwargs):
        """
        Return a BaseInlineFormSet class for use on the admin add/change views.
        """
        if 'fields' in kwargs:
            fields = kwargs.pop('fields')
        else:
            fields = None
        
        if self.exclude is None:
            exclude = []
        else:
            exclude = list(self.exclude)
        exclude.extend(self.get_readonly_fields(request, obj))
        
        if self.exclude is None and hasattr(self.form, '_meta') and self.form._meta.exclude:
            exclude.extend(self.form._meta.exclude)
            
        exclude = exclude or None

        defaults = {
            "form": self.form,
            "formset": self.formset,
            "fk_name": self.fk_name,
            "fields": fields,
            "exclude": exclude,
            "formfield_callback": partial(self.formfield_for_dbfield, request=request),
            "extra": self.get_extra(request, obj, **kwargs),
            "min_num": self.get_min_num(request, obj, **kwargs),
            "max_num": self.get_max_num(request, obj, **kwargs),
            "can_delete": self.can_delete,
            **kwargs,
        }
        
        return super().get_formset(request, obj, **defaults)

class VStackedInline(VInlineModelAdmin):
    template = "vadmin/edit_inline/stacked.html"
    
    class Media:
        css = {
            'all': ['admin/css/forms.css']
        }
        js = [
            'admin/js/vendor/jquery/jquery.js',
            'admin/js/jquery.init.js',
            'admin/js/core.js',
            'admin/js/admin/RelatedObjectLookups.js',
            'admin/js/actions.js',
            'admin/js/urlify.js',
            'admin/js/prepopulate.js',
            'admin/js/vendor/xregexp/xregexp.min.js',
            'admin/js/inlines.js',
        ]

class VTabularInline(VInlineModelAdmin):
    template = "vadmin/edit_inline/tabular.html"
    
    class Media:
        css = {
            'all': ['admin/css/forms.css']
        }
        js = [
            'admin/js/vendor/jquery/jquery.js',
            'admin/js/jquery.init.js',
            'admin/js/core.js',
            'admin/js/admin/RelatedObjectLookups.js',
            'admin/js/actions.js',
            'admin/js/urlify.js',
            'admin/js/prepopulate.js',
            'admin/js/vendor/xregexp/xregexp.min.js',
            'admin/js/inlines.js',
        ]
