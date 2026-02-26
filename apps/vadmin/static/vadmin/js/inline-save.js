(function($) {
    'use strict';
    
    $(document).ready(function() {
        // Add "Save Inlines" button if not present, or bind to existing save
        // We'll bind to the main form submit but check if it's triggered by a specific button if needed
        // For now, let's assume standard save buttons submit the form.
        // We can add a specific "AJAX Save" button or intercept standard submit.
        
        // Intercept form submission
        $('form').on('submit', function(e) {
            var form = $(this);
            // Check if we should use AJAX (e.g. data attribute or specific button)
            // Or if we want to enforce AJAX for all inline saves
            // Let's add a data attribute to the form in the template to enable this mode
            if (form.data('ajax-save')) {
                e.preventDefault();
                
                var formData = new FormData(this);
                // Add specific flag for backend
                formData.append('ajax_save', 'true');
                
                $.ajax({
                    url: form.attr('action'),
                    type: 'POST',
                    data: formData,
                    processData: false,
                    contentType: false,
                    headers: {
                        'X-Requested-With': 'XMLHttpRequest',
                        'X-CSRFToken': $('input[name="csrfmiddlewaretoken"]').val()
                    },
                    success: function(response) {
                        if (response.status === 'success') {
                            var toastHtml = `
                                <div class="position-fixed bottom-0 end-0 p-3" style="z-index: 11">
                                  <div id="liveToast" class="toast show bg-success text-white" role="alert" aria-live="assertive" aria-atomic="true">
                                    <div class="toast-header">
                                      <strong class="me-auto">Success</strong>
                                      <button type="button" class="btn-close" data-bs-dismiss="toast" aria-label="Close"></button>
                                    </div>
                                    <div class="toast-body">
                                      ${response.message || 'Saved successfully.'}
                                    </div>
                                  </div>
                                </div>
                            `;
                            $('body').append(toastHtml);
                            setTimeout(function() {
                                $('.toast').remove();
                                if (response.formsets_html) {
                                    // Replace formsets and re-initialize
                                    $.each(response.formsets_html, function(prefix, html) {
                                        var group = $('#' + prefix + '-group');
                                        if (group.length) {
                                            group.replaceWith(html);
                                            
                                            // Re-initialize formset
                                            // Use django.jQuery if available, otherwise standard jQuery
                                            var $jq = window.django ? window.django.jQuery : $;
                                            var newGroup = $jq('#' + prefix + '-group');
                                            
                                            if (newGroup.length) {
                                                var data = newGroup.data();
                                                if (data && data.inlineFormset) {
                                                    var inlineOptions = data.inlineFormset;
                                                    switch(data.inlineType) {
                                                    case "stacked":
                                                        if (newGroup.stackedFormset) {
                                                            newGroup.stackedFormset(inlineOptions);
                                                        }
                                                        break;
                                                    case "tabular":
                                                        if (newGroup.tabularFormset) {
                                                            newGroup.tabularFormset(inlineOptions);
                                                        }
                                                        break;
                                                    }
                                                }
                                            }
                                        }
                                    });
                                } else {
                                    window.location.reload();
                                }
                            }, 1500);
                        } else {
                            // Handle errors
                            // Ideally, backend returns HTML with errors or JSON errors map
                            if (response.errors_html) {
                                // Replace form with error form
                                // This is hard.
                                // Fallback: Alert errors
                                alert('Error saving: ' + JSON.stringify(response.errors));
                            } else {
                                alert('Error saving.');
                            }
                        }
                    },
                    error: function(xhr, status, error) {
                        alert('Server error: ' + error);
                    }
                });
            }
        });
    });
})(django.jQuery);
