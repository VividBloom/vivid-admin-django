from django.contrib import admin
from django.contrib.admin import ModelAdmin, helpers
from django.db import transaction
from django.http import JsonResponse
from django.template.loader import render_to_string
from django.template.response import TemplateResponse
from django.utils.translation import gettext_lazy as _

from .helpers import VInlineAdminFormSet
from .patterns.inline import VStackedInline, VTabularInline


class VModelAdmin(ModelAdmin):
    """
    Base ModelAdmin for VAdmin application.
    Implements Bootstrap-friendly templates and enhanced features.
    """
    # Override default templates to use VAdmin's Bootstrap templates
    change_list_template = "vadmin/change_list.html"
    change_form_template = "vadmin/change_form.html"
    delete_confirmation_template = "vadmin/delete_confirmation.html"
    object_history_template = "vadmin/object_history.html"
    
    # Default configuration
    list_per_page = 20
    list_max_show_all = 200
    show_full_result_count = True
    
    # Enable bulk save for inlines (skips save() signals but much faster)
    bulk_inline_save = True

    class Media:
        js = ('vadmin/js/inline-save.js',)
    
    def get_list_display(self, request):
        """
        Return a sequence containing the fields to be displayed on the changelist.
        """
        return super().get_list_display(request)

    def get_inline_formsets(self, request, formsets, inline_instances, obj=None):
        """
        Return a list of InlineAdminFormSet objects, ensuring dynamic formset generation.
        Rewrite to ensure compatibility with VAdmin's inline templates and JS.
        """
        inline_admin_formsets = []
        for inline, formset in zip(inline_instances, formsets):
            fieldsets = list(inline.get_fieldsets(request, obj))
            readonly = list(inline.get_readonly_fields(request, obj))
            prepopulated = dict(inline.get_prepopulated_fields(request, obj))
            inline_admin_formset = VInlineAdminFormSet(
                inline, formset, fieldsets, prepopulated, readonly, model_admin=self,
            )
            inline_admin_formsets.append(inline_admin_formset)
        return inline_admin_formsets

    def save_formset(self, request, form, formset, change):
        """
        Given an inline formset save it to the database.
        Supports bulk_create/bulk_update if bulk_inline_save is True.
        """
        if self.bulk_inline_save and hasattr(formset, 'model'):
            # Bulk save implementation
            instances = formset.save(commit=False)
            
            # Handle deletions
            for obj in formset.deleted_objects:
                obj.delete()

            new_objs = []
            update_objs = []
            
            for obj in instances:
                if not obj.pk:
                    new_objs.append(obj)
                else:
                    update_objs.append(obj)
            
            if new_objs:
                formset.model.objects.bulk_create(new_objs)
                
            if update_objs:
                # Identify fields to update. 
                # We'll update all fields present in the form definition that are on the model.
                fields = list(formset.form.base_fields.keys())
                model_fields = [f.name for f in formset.model._meta.fields]
                update_fields = [f for f in fields if f in model_fields]
                
                if update_fields:
                    formset.model.objects.bulk_update(update_objs, update_fields)
            
            formset.save_m2m()
        else:
            formset.save()

    def _get_formsets_html(self, request, obj):
        """Helper to render all inline formsets for the object"""
        if not obj:
            return {}
            
        # Re-create formsets
        # Use private method _create_formsets from ModelAdmin if available, or manual logic
        if hasattr(self, '_create_formsets'):
            formsets, inline_instances = self._create_formsets(request, obj, change=True)
        else:
            # Fallback for older Django versions or if method is missing
            formsets, inline_instances = self.get_formsets_with_inlines(request, obj)
            
        inline_admin_formsets = self.get_inline_formsets(request, formsets, inline_instances, obj)
        
        html_data = {}
        for inline_admin_formset in inline_admin_formsets:
             context = {
                 'inline_admin_formset': inline_admin_formset,
                 'opts': self.opts,
                 'change': True,
                 'is_popup': False,
                 'save_as': False,
                 'has_add_permission': self.has_add_permission(request),
                 'has_change_permission': self.has_change_permission(request, obj),
                 'has_delete_permission': self.has_delete_permission(request, obj),
                 'has_view_permission': self.has_view_permission(request, obj),
                 'has_editable_inline_admin_formsets': True,
             }
             html = render_to_string(
                 inline_admin_formset.opts.template,
                 context,
                 request=request
             )
             html_data[inline_admin_formset.formset.prefix] = html
             
        return html_data

    def _json_response(self, request, context):
        """Return JSON response for AJAX requests"""
        if 'errors' in context:
            return JsonResponse({
                'status': 'error',
                'errors': context['errors'], # Need to serialize errors
                'message': _('Please correct the errors below.')
            }, status=200) # Use 200 to allow frontend processing
        
        return JsonResponse({'status': 'success'})

    def change_view(self, request, object_id, form_url='', extra_context=None):
        response = super().change_view(request, object_id, form_url, extra_context)
        
        # Check for AJAX
        if request.headers.get('x-requested-with') == 'XMLHttpRequest' or request.POST.get('ajax_save'):
            if response.status_code == 302:
                # Success redirect - fetch object and return new formsets
                obj = self.get_object(request, object_id)
                formsets_html = self._get_formsets_html(request, obj)
                
                return JsonResponse({
                    'status': 'success',
                    'message': _('The {name} "{obj}" was changed successfully.').format(
                        name=self.opts.verbose_name, obj=obj
                    ),
                    'formsets_html': formsets_html
                })
            
            elif isinstance(response, TemplateResponse):
                # Validation error
                # Extract errors from context
                errors = {}
                if 'errors' in response.context_data:
                    # AdminErrorList to list
                    errors['__all__'] = [str(e) for e in response.context_data['errors']]
                
                if 'adminform' in response.context_data:
                    for field, error_list in response.context_data['adminform'].form.errors.items():
                         errors[field] = [str(e) for e in error_list]

                if 'inline_admin_formsets' in response.context_data:
                    # Inline errors
                    for i, inline_admin_formset in enumerate(response.context_data['inline_admin_formsets']):
                         if inline_admin_formset.formset.errors:
                             # errors is a list of dicts
                             inline_errors = []
                             for form_errors in inline_admin_formset.formset.errors:
                                 clean_errors = {}
                                 for f, e in form_errors.items():
                                     clean_errors[f] = [str(err) for err in e]
                                 inline_errors.append(clean_errors)
                             errors[f'{inline_admin_formset.formset.prefix}'] = inline_errors
                         
                         if inline_admin_formset.formset.non_form_errors():
                             errors[f'{inline_admin_formset.formset.prefix}_non_form_errors'] = [str(e) for e in inline_admin_formset.formset.non_form_errors()]
                
                return JsonResponse({
                    'status': 'error',
                    'errors': errors,
                    'message': _('Please correct the errors below.')
                }, status=200)
        
        return response

    def add_view(self, request, form_url='', extra_context=None):
        response = super().add_view(request, form_url, extra_context)
        
        if request.headers.get('x-requested-with') == 'XMLHttpRequest' or request.POST.get('ajax_save'):
            if response.status_code == 302:
                 return JsonResponse({
                    'status': 'success',
                    'message': _('The {name} was added successfully.').format(name=self.opts.verbose_name)
                })
            elif isinstance(response, TemplateResponse):
                # Same error handling as change_view. 
                # Refactor if needed, but for now duplicate logic for safety.
                errors = {}
                if 'errors' in response.context_data:
                    errors['__all__'] = [str(e) for e in response.context_data['errors']]
                
                if 'adminform' in response.context_data:
                    for field, error_list in response.context_data['adminform'].form.errors.items():
                         errors[field] = [str(e) for e in error_list]
                
                if 'inline_admin_formsets' in response.context_data:
                    for i, inline_admin_formset in enumerate(response.context_data['inline_admin_formsets']):
                         if inline_admin_formset.formset.errors:
                             inline_errors = []
                             for form_errors in inline_admin_formset.formset.errors:
                                 clean_errors = {}
                                 for f, e in form_errors.items():
                                     clean_errors[f] = [str(err) for err in e]
                                 inline_errors.append(clean_errors)
                             errors[f'{inline_admin_formset.formset.prefix}'] = inline_errors

                return JsonResponse({
                    'status': 'error',
                    'errors': errors,
                    'message': _('Please correct the errors below.')
                }, status=200)

        return response

    def save_related(self, request, form, formsets, change):
        """
        Given the ``HttpRequest``, the parent ``ModelForm`` instance, the
        list of inline formsets and a boolean value based on whether the
        parent is being added or changed, save the related objects to the
        database.
        """
        form.save_m2m()
        for formset in formsets:
            self.save_formset(request, form, formset, change=change)
