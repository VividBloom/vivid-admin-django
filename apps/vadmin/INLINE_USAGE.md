# VAdmin Inline Editing Documentation

## Overview
The VAdmin inline editing module (`vadmin.patterns.inline`) provides a production-grade implementation of Django's inline editing features, fully compatible with `django.contrib.admin`'s core behavior while offering enhanced Bootstrap 5 styling and dynamic JavaScript interactions.

## Key Features
- **Full Parity with Native Admin**: Supports `StackedInline` and `TabularInline` with identical behavior.
- **Dynamic Row Management**: Uses native Django admin JS (`inlines.js`) for robust add/delete/reorder functionality.
- **Bootstrap 5 Integration**: Templates are styled with Bootstrap 5 for a modern, responsive UI.
- **Advanced Features**: Supports `prepopulated_fields`, `filter_horizontal`, `filter_vertical`, and permission-based controls.
- **Robust Architecture**: Uses `VInlineAdminFormSet` to ensure proper `empty_form` handling for dynamic client-side row addition.
- **Bulk Save Operations**: Optimized for handling large numbers of inlines (1000+) with high performance.
- **Transactional Integrity**: Full rollback support on validation or database errors.

## Usage

### 1. Define Inline Classes
Inherit from `VStackedInline` or `VTabularInline` instead of `admin.StackedInline` or `admin.TabularInline`.

```python
from apps.vadmin.patterns.inline import VStackedInline, VTabularInline
from .models import ChildModel

class ChildInline(VTabularInline):
    model = ChildModel
    extra = 1
    fields = ('name', 'age', 'is_active')
    # Optional: Custom settings
    min_num = 0
    max_num = 10
    can_delete = True
```

### 2. Register with ModelAdmin
Use `VModelAdmin` (REQUIRED) to register the inlines. `VModelAdmin` ensures the correct formset class (`VInlineAdminFormSet`) is used.

```python
from apps.vadmin.options import VModelAdmin
from django.contrib import admin
from .models import ParentModel

@admin.register(ParentModel)
class ParentAdmin(VModelAdmin):
    inlines = [ChildInline]
    # ... other configuration
    
    # Enable bulk save for performance optimization
    bulk_inline_save = True 
```

## Advanced Features

### Bulk Inline Save
For scenarios involving large numbers of inline items (e.g., importing data, batch processing), enable `bulk_inline_save = True` in your `VModelAdmin` class.

- **Mechanism**: Uses `bulk_create` for new items and `bulk_update` for existing items.
- **Performance**: Capable of saving 1000+ inline items in under 1 second (benchmark: ~0.7s for 1000 items).
- **Caveats**: 
    - The `save()` method of the inline model is **NOT** called.
    - `pre_save` and `post_save` signals are **NOT** sent for inline models.
    - `save_m2m()` is called after bulk operations.

### Transaction Rollback
All save operations (parent + inlines) are wrapped in a database transaction (via `transaction.atomic`).
- If **any** validation fails (parent or inline), no data is persisted.
- If a database error occurs during bulk save, the entire transaction is rolled back, ensuring data consistency.

### AJAX Support
`VModelAdmin` automatically detects AJAX requests (via `X-Requested-With: XMLHttpRequest` or `ajax_save` parameter).
- **Success**: Returns JSON `{ "status": "success", "message": "...", "formsets_html": "..." }`.
- **Error**: Returns JSON `{ "status": "error", "errors": { "field": ["error"], "prefix-0-field": ["error"] } }`.
- **Frontend**: The `inlines.js` and `vadmin` templates are designed to handle these responses and update the DOM dynamically.

## Compatibility & Architecture

### Native Admin Compatibility
The module is designed to be a drop-in replacement. It uses the same context variables and JS hooks as `django.contrib.admin`, ensuring that third-party admin extensions compatible with standard inlines should largely work with VAdmin inlines.

### JavaScript Integration
The implementation relies on `admin/js/inlines.js` and related scripts (jQuery, RelatedObjectLookups). These are automatically included via the `Media` class in `VInlineModelAdmin`.
Ensure your base template includes the `{{ media }}` context variable in the `<head>` or before the closing `</body>` tag (handled automatically by `VModelAdmin` templates).

### Template Structure
- **Tabular**: `vadmin/edit_inline/tabular.html` - Renders a table with dynamic rows.
- **Stacked**: `vadmin/edit_inline/stacked.html` - Renders a card-based layout for each inline form.

Both templates include an explicit "empty form" template (hidden) used by `inlines.js` to generate new rows on the client side without server round-trips.

### Compatibility Scheme (Co-existence with Native Admin)
If you need to mix `VAdmin` and native `Django Admin`:
1. **Use VModelAdmin for VAdmin views**: Ensure your custom admin classes inherit from `VModelAdmin` to get the enhanced inline functionality.
2. **Standard ModelAdmin**: Standard `admin.ModelAdmin` will continue to work with standard `admin.StackedInline`/`admin.TabularInline` as expected.
3. **Hybrid Usage**: You can use `VStackedInline`/`VTabularInline` with standard `admin.ModelAdmin`, BUT you must override `get_inline_formsets` to use `VInlineAdminFormSet`.
