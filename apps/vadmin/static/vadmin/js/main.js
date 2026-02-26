// Vivid Admin Main JS

$(document).ready(function() {
    'use strict'
    
    // Sidebar toggle behavior
    $('#sidebarCollapse').on('click', function() {
        $('#sidebarMenu').toggleClass('active');
    });

    // Initialize tooltips
    var tooltipTriggerList = [].slice.call(document.querySelectorAll('[data-bs-toggle="tooltip"]'))
    var tooltipList = tooltipTriggerList.map(function (tooltipTriggerEl) {
      return new bootstrap.Tooltip(tooltipTriggerEl)
    })
    
    // Confirm delete actions
    $('.deletelink').on('click', function(e) {
        if (!confirm('Are you sure you want to delete this item?')) {
            e.preventDefault();
        }
    });

    // Dynamic message closing
    setTimeout(function() {
        $('.alert-dismissible').fadeOut('slow', function() {
            $(this).remove();
        });
    }, 5000);

    // Table to Card View: Inject data-label attributes for responsive tables
    const tables = document.querySelectorAll('#result_list, .tabular table');
    tables.forEach(table => {
        const headers = Array.from(table.querySelectorAll('thead th')).map(th => th.innerText.trim());
        const rows = table.querySelectorAll('tbody tr');
        
        rows.forEach(row => {
            const cells = row.querySelectorAll('td, th');
            cells.forEach((cell, index) => {
                if (headers[index]) {
                    cell.setAttribute('data-label', headers[index]);
                }
            });
        });
    });

    // Ensure action select box has form-select class
    const actionSelects = document.querySelectorAll('.actions select');
    actionSelects.forEach(el => el.classList.add('form-select', 'form-select-sm', 'd-inline-block', 'w-auto'));
});
