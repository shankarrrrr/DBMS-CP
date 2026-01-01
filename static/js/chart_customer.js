/**
 * Customer Transaction Chart
 * Fetches transaction data and renders a line chart using Chart.js
 * Requirements: 13.1, 13.3, 13.4, 13.5
 */

document.addEventListener('DOMContentLoaded', function() {
    const canvas = document.getElementById('transactionChart');
    
    if (!canvas) {
        console.error('Transaction chart canvas not found');
        return;
    }

    // Fetch chart data from the endpoint
    fetch('/chart-data')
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

            // Create the line chart
            const ctx = canvas.getContext('2d');
            new Chart(ctx, {
                type: 'line',
                data: {
                    labels: data.labels,
                    datasets: [{
                        label: 'Transaction Amount ($)',
                        data: data.data,
                        borderColor: 'rgb(75, 192, 192)',
                        backgroundColor: 'rgba(75, 192, 192, 0.2)',
                        borderWidth: 2,
                        tension: 0.3,
                        fill: true,
                        pointRadius: 4,
                        pointHoverRadius: 6,
                        pointBackgroundColor: 'rgb(75, 192, 192)',
                        pointBorderColor: '#fff',
                        pointBorderWidth: 2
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
                            mode: 'index',
                            intersect: false,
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
                                    return 'Amount: $' + context.parsed.y.toFixed(2);
                                }
                            }
                        }
                    },
                    scales: {
                        y: {
                            beginAtZero: true,
                            ticks: {
                                callback: function(value) {
                                    return '$' + value.toFixed(2);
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
                                minRotation: 45
                            },
                            grid: {
                                display: false
                            }
                        }
                    },
                    interaction: {
                        mode: 'nearest',
                        axis: 'x',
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
    messageDiv.innerHTML = '<p class="mb-0">No transaction data available yet.</p><p class="small">Make a deposit, withdrawal, or transfer to see your transaction trends.</p>';
    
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
