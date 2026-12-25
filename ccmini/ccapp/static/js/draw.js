function drawChart(data, labels, title, type='pie', canvasId='myChart', colors=null) {
    const ctx = document.getElementById(canvasId);
    if (!ctx) return;

    if (!colors) {
        colors = [];
        for (let i = 0; i < data.length; i++)
            colors.push(`rgb(${parseInt(Math.random() * 255)}, ${parseInt(Math.random() * 255)}, ${parseInt(Math.random() * 255)})`);
    }

    let options = {};
    if (type === 'bar') {
        options = {
            scales: {
                y: {
                    beginAtZero: true,
                    ticks: {
                        callback: function (value) {
                            return value.toLocaleString('vi-VN') + ' đ';
                        }
                    }
                }
            },
            plugins: {
                tooltip: {
                    callbacks: {
                        label: function (context) {
                            return title + ': ' + context.parsed.y.toLocaleString('vi-VN') + ' đ';
                        }
                    }
                }
            }
        };
    } else if (type === 'pie') {
        options = {
            plugins: {
                legend: {
                    position: 'right'
                }
            }
        };
    }

    new Chart(ctx, {
        type: type,
        data: {
            labels: labels,
            datasets: [{
                label: title,
                data: data,
                borderWidth: 1,
                backgroundColor: colors
            }]
        },
        options: options
    });
}