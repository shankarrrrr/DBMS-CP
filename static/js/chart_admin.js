/**
 * Admin Employee Salary Chart
 * Fetches employee data and renders a bar chart using Chart.js
 * Requirements: 13.2, 13.3, 13.4, 13.5
 */

document.addEventListener('DOMContentLoaded', function() {
    const canvas = document.getElementById('salaryChart');
    
    if (!canvas) {
        console.error('Salary chart canvas not found');
        return;
    }

    // Fetch chart data from the admin endpoint
    fetch('/admin/chart-data')
        .then(response => {
            if (!response.ok) {
                throw new Error('Failed to fetch chart data');
            }
            return response.json();
        })
        .then(data => {
            // Check if data is available
            if (!data.labels || !data.data || data.labels.length === 0) {
                displayNoDataMessage(canvas);
                return;
            }

            // Create the bar chart
            const ctx = canvas.getContext('2d');
            new Chart(ctx, {
                type: 'bar',
                data: {
                    labels: data.labels,
                    datasets: [{
                        label: 'Employee Salary ($)',
                        data: data.data,
                        backgroundColor: 'rgba(54, 162, 235, 0.6)',
                        borderColor: 'rgba(54, 162, 235, 1)',
                        borderWidth: 2,
                        borderRadius: 5,
                        hoverBackgroundColor: 'rgba(54, 162, 235, 0.8)',
                        hoverBorderColor: 'rgba(54, 162, 235, 1)'
                    }]
                },
                options: {
                    responsive: true,
                    maintainAspectRatio: true,
                    plugins: {
                        legend: {
                            display: true,
                            position: 'top',
                            labels: {
                                font: {
                                    size: 12
                                },
                                padding: 15
                            }
                        },
                        tooltip: {
                            enabled: true,
                            backgroundColor: 'rgba(0, 0, 0, 0.8)',
                            titleFont: {
                                size: 14
                            },
                            bodyFont: {
                                size: 13
                            },
                            padding: 10,
                            callbacks: {
                                label: function(context) {
                                    return 'Salary: $' + context.parsed.y.toFixed(2);
                                }
                            }
                        }
                    },
                    scales: {
                        y: {
                            beginAtZero: true,
                            ticks: {
                                callback: function(value) {
                                    return '$' + value.toLocaleString();
                                },
                                font: {
                                    size: 11
                                }
                            },
                            grid: {
                                color: 'rgba(0, 0, 0, 0.1)'
                            }
                        },
                        x: {
                            ticks: {
                                font: {
                                    size: 11
                                },
                                maxRotation: 45,
                                minRotation: 0
                            },
                            grid: {
                                display: false
                            }
                        }
                    },
                    interaction: {
                        mode: 'index',
                        intersect: false
                    }
                }
            });
        })
        .catch(error => {
            console.error('Error loading chart data:', error);
            displayErrorMessage(canvas);
        });
});

/**
 * Display a message when no data is available
 */
function displayNoDataMessage(canvas) {
    const ctx = canvas.getContext('2d');
    const parent = canvas.parentElement;
    
    // Hide canvas
    canvas.style.display = 'none';
    
    // Create message element
    const messageDiv = document.createElement('div');
    messageDiv.className = 'text-center text-muted py-5';
    messageDiv.innerHTML = '<p class="mb-0">No employee data available yet.</p><p class="small">Add employees to see the salary distribution chart.</p>';
    
    parent.appendChild(messageDiv);
}

/**
 * Display an error message when chart data fails to load
 */
function displayErrorMessage(canvas) {
    const ctx = canvas.getContext('2d');
    const parent = canvas.parentElement;
    
    // Hide canvas
    canvas.style.display = 'none';
    
    // Create error message element
    const errorDiv = document.createElement('div');
    errorDiv.className = 'alert alert-warning text-center';
    errorDiv.innerHTML = '<i class="bi bi-exclamation-triangle"></i> Unable to load chart data. Please refresh the page.';
    
    parent.appendChild(errorDiv);
}
