// CMMS Main JavaScript

document.addEventListener('DOMContentLoaded', function() {
    // Initialize tooltips
    var tooltipTriggerList = [].slice.call(document.querySelectorAll('[data-bs-toggle="tooltip"]'));
    var tooltipList = tooltipTriggerList.map(function (tooltipTriggerEl) {
        return new bootstrap.Tooltip(tooltipTriggerEl);
    });

    // Initialize popovers
    var popoverTriggerList = [].slice.call(document.querySelectorAll('[data-bs-toggle="popover"]'));
    var popoverList = popoverTriggerList.map(function (popoverTriggerEl) {
        return new bootstrap.Popover(popoverTriggerEl);
    });

    // Auto-hide alerts after 5 seconds
    setTimeout(function() {
        var alerts = document.querySelectorAll('.alert');
        alerts.forEach(function(alert) {
            var bsAlert = new bootstrap.Alert(alert);
            bsAlert.close();
        });
    }, 5000);

    // Add loading state to forms
    var forms = document.querySelectorAll('form');
    forms.forEach(function(form) {
        form.addEventListener('submit', function() {
            var submitBtn = form.querySelector('button[type="submit"]');
            if (submitBtn) {
                submitBtn.innerHTML = '<i class="fas fa-spinner fa-spin me-2"></i>Processing...';
                submitBtn.disabled = true;
            }
        });
    });

    // Add page transition effect
    document.body.classList.add('page-transition');
});

// Utility functions
function showAlert(message, type = 'info') {
    var alertContainer = document.querySelector('.container-fluid');
    if (alertContainer) {
        var alertDiv = document.createElement('div');
        alertDiv.className = `alert alert-${type} alert-dismissible fade show`;
        alertDiv.innerHTML = `
            ${message}
            <button type="button" class="btn-close" data-bs-dismiss="alert"></button>
        `;
        alertContainer.insertBefore(alertDiv, alertContainer.firstChild);
        
        // Auto-hide after 5 seconds
        setTimeout(function() {
            var bsAlert = new bootstrap.Alert(alertDiv);
            bsAlert.close();
        }, 5000);
    }
}

function confirmAction(message, callback) {
    if (confirm(message)) {
        callback();
    }
}

// Dashboard specific functions
function updateDashboardStats() {
    // This function would typically make an AJAX call to update dashboard statistics
    // For now, it's a placeholder for future implementation
    console.log('Updating dashboard statistics...');
}

// Equipment management functions
function filterEquipment() {
    var form = document.querySelector('form[method="get"]');
    if (form) {
        form.submit();
    }
}

function clearFilters() {
    var form = document.querySelector('form[method="get"]');
    if (form) {
        var inputs = form.querySelectorAll('input, select');
        inputs.forEach(function(input) {
            if (input.type === 'text' || input.type === 'search') {
                input.value = '';
            } else if (input.type === 'select-one') {
                input.selectedIndex = 0;
            }
        });
        form.submit();
    }
}

// Work order management functions
function updateWorkOrderStatus(workOrderId, newStatus) {
    // This would typically make an AJAX call to update work order status
    console.log(`Updating work order ${workOrderId} to status: ${newStatus}`);
}

function assignWorkOrder(workOrderId, userId) {
    // This would typically make an AJAX call to assign work order
    console.log(`Assigning work order ${workOrderId} to user ${userId}`);
}

// Spare parts management functions
function updateStockLevel(partId, newStock) {
    // This would typically make an AJAX call to update stock level
    console.log(`Updating part ${partId} stock to ${newStock}`);
}

function reorderPart(partId) {
    // This would typically make an AJAX call to create a reorder request
    console.log(`Creating reorder request for part ${partId}`);
}

// Chart functions for dashboard
function createEquipmentStatusChart(data) {
    var ctx = document.getElementById('equipmentStatusChart');
    if (ctx) {
        new Chart(ctx, {
            type: 'doughnut',
            data: {
                labels: data.labels,
                datasets: [{
                    data: data.values,
                    backgroundColor: [
                        '#28a745', // Operational
                        '#ffc107', // Maintenance
                        '#dc3545', // Out of Service
                        '#6c757d'  // Retired
                    ]
                }]
            },
            options: {
                responsive: true,
                maintainAspectRatio: false,
                plugins: {
                    legend: {
                        position: 'bottom'
                    }
                }
            }
        });
    }
}

function createWorkOrderPriorityChart(data) {
    var ctx = document.getElementById('workOrderPriorityChart');
    if (ctx) {
        new Chart(ctx, {
            type: 'bar',
            data: {
                labels: data.labels,
                datasets: [{
                    label: 'Work Orders',
                    data: data.values,
                    backgroundColor: [
                        '#dc3545', // Emergency
                        '#fd7e14', // Urgent
                        '#ffc107', // High
                        '#17a2b8', // Medium
                        '#6c757d'  // Low
                    ]
                }]
            },
            options: {
                responsive: true,
                maintainAspectRatio: false,
                scales: {
                    y: {
                        beginAtZero: true
                    }
                }
            }
        });
    }
}

// Search functionality
function performSearch(query) {
    var searchInput = document.querySelector('input[name="search"]');
    if (searchInput) {
        searchInput.value = query;
        var form = searchInput.closest('form');
        if (form) {
            form.submit();
        }
    }
}

// Keyboard shortcuts
document.addEventListener('keydown', function(e) {
    // Ctrl + K for search
    if (e.ctrlKey && e.key === 'k') {
        e.preventDefault();
        var searchInput = document.querySelector('input[name="search"]');
        if (searchInput) {
            searchInput.focus();
        }
    }
    
    // Escape to clear search
    if (e.key === 'Escape') {
        var searchInput = document.querySelector('input[name="search"]');
        if (searchInput && searchInput.value) {
            searchInput.value = '';
            var form = searchInput.closest('form');
            if (form) {
                form.submit();
            }
        }
    }
});

// Export functions
function exportToCSV(tableId, filename) {
    var table = document.getElementById(tableId);
    if (table) {
        var csv = [];
        var rows = table.querySelectorAll('tr');
        
        for (var i = 0; i < rows.length; i++) {
            var row = [], cols = rows[i].querySelectorAll('td, th');
            
            for (var j = 0; j < cols.length; j++) {
                var text = cols[j].innerText.replace(/"/g, '""');
                row.push('"' + text + '"');
            }
            
            csv.push(row.join(','));
        }
        
        var csvContent = csv.join('\n');
        var blob = new Blob([csvContent], { type: 'text/csv' });
        var url = window.URL.createObjectURL(blob);
        var a = document.createElement('a');
        a.href = url;
        a.download = filename || 'export.csv';
        a.click();
        window.URL.revokeObjectURL(url);
    }
}

// Print functions
function printPage() {
    window.print();
}

function printTable(tableId) {
    var table = document.getElementById(tableId);
    if (table) {
        var newWindow = window.open('', '_blank');
        newWindow.document.write(`
            <html>
                <head>
                    <title>Print</title>
                    <style>
                        body { font-family: Arial, sans-serif; }
                        table { border-collapse: collapse; width: 100%; }
                        th, td { border: 1px solid #ddd; padding: 8px; text-align: left; }
                        th { background-color: #f2f2f2; }
                    </style>
                </head>
                <body>
                    ${table.outerHTML}
                </body>
            </html>
        `);
        newWindow.document.close();
        newWindow.print();
    }
}
