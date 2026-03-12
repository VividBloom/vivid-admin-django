from django import template
from django.contrib.admin.views.main import PAGE_VAR
from django.utils.html import format_html
from django.utils.safestring import mark_safe

register = template.Library()

@register.simple_tag
def vadmin_paginator_number(cl, i):
    """
    Generates an individual page index link in a paginated list.
    """
    if i == ".":
        return format_html('<li class="page-item disabled"><span class="page-link">...</span></li>')
    elif i == cl.page_num:
        return format_html('<li class="page-item active" aria-current="page"><span class="page-link">{}</span></li>', i)
    else:
        return format_html(
            '<li class="page-item"><a href="{}" class="page-link">{}</a></li>',
            cl.get_query_string({PAGE_VAR: i}),
            i,
        )

@register.inclusion_tag('vadmin/submit_line.html', takes_context=True)
def vadmin_submit_row(context):
    """
    Displays the row of buttons for delete and save.
    """
    opts = context['opts']
    change = context['change']
    is_popup = context['is_popup']
    save_as = context['save_as']
    ctx = {
        'opts': opts,
        'show_delete_link': (
            not is_popup and context['has_delete_permission'] and
            change and context.get('show_delete', True)
        ),
        'show_save_as_new': not is_popup and change and save_as,
        'show_save_and_add_another': (
            context['has_add_permission'] and not is_popup and
            (not save_as or context['add'])
        ),
        'show_save_and_continue': not is_popup and context['has_change_permission'],
        'is_popup': is_popup,
        'show_save': True,
        'preserved_filters': context.get('preserved_filters'),
    }
    if context.get('original') is not None:
        ctx['original'] = context['original']
    return ctx
