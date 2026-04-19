// Get canvas elements
const barCtx = document.getElementById('barChart').getContext('2d');
const pieCtx = document.getElementById('pieChart').getContext('2d');

// -------- BAR CHART --------
new Chart(barCtx, {
    type: 'bar',
    data: {
        labels: ['Facebook', 'Instagram', 'Google Ads'],
        datasets: [{
            label: 'Conversions',
            data: [12, 19, 8],
            backgroundColor: [
                '#2d6cdf',
                '#4dabf7',
                '#74c0fc'
            ],
            borderRadius: 5
        }]
    },
    options: {
        responsive: true,
        maintainAspectRatio: false,
        plugins: {
            legend: {
                display: false
            }
        },
        scales: {
            y: {
                beginAtZero: true
            }
        }
    }
});
new Chart(ctx, {
    type: 'bar',
    data: {
        labels: labels,
        datasets: [{
            label: 'Conversions',
            data: values
        }]
    }
});

// -------- PIE CHART --------
new Chart(pieCtx, {
    type: 'pie',
    data: {
        labels: ['Facebook', 'Instagram', 'Google Ads'],
        datasets: [{
            data: [30, 50, 20],
            backgroundColor: [
                '#ff6b6b',
                '#ffd43b',
                '#51cf66'
            ]
        }]
    },
    options: {
        responsive: true,
        maintainAspectRatio: false
    }
});


// -------- AI RECOMMENDATION --------
const bestPlatform = "Instagram";

document.getElementById("recommendationText").innerText =
    bestPlatform + " is performing best. Increase budget for better ROI.";