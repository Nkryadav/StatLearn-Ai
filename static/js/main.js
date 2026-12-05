// StatLearn AI — Main JavaScript

// === Auto-dismiss alerts after 5s ===
document.addEventListener('DOMContentLoaded', function () {
    const alerts = document.querySelectorAll('.alert-dismissible');
    alerts.forEach(function (alert) {
        setTimeout(function () {
            const closeBtn = alert.querySelector('.btn-close');
            if (closeBtn) closeBtn.click();
        }, 5000);
    });

    // === Mobile sidebar toggle ===
    const sidebar = document.getElementById('sidebar');
    document.addEventListener('click', function (e) {
        if (sidebar && sidebar.classList.contains('open') &&
            !sidebar.contains(e.target) &&
            !e.target.closest('[onclick="toggleSidebar()"]')) {
            sidebar.classList.remove('open');
        }
    });

    // === Active nav link highlighting ===
    const currentPath = window.location.pathname;
    document.querySelectorAll('.sidebar-nav .nav-link').forEach(function (link) {
        const href = link.getAttribute('href');
        if (href && href !== '/' && currentPath.startsWith(href)) {
            link.classList.add('active');
        }
    });

    // === Confirm on dangerous form submissions ===
    document.querySelectorAll('form[data-confirm]').forEach(function (form) {
        form.addEventListener('submit', function (e) {
            const msg = form.dataset.confirm || 'Are you sure?';
            if (!confirm(msg)) e.preventDefault();
        });
    });

    // === Auto-resize textareas ===
    document.querySelectorAll('textarea.auto-resize').forEach(function (ta) {
        ta.addEventListener('input', function () {
            this.style.height = 'auto';
            this.style.height = Math.min(this.scrollHeight, 200) + 'px';
        });
    });

    // === Tooltips initialization (Bootstrap) ===
    const tooltipEls = document.querySelectorAll('[data-bs-toggle="tooltip"]');
    tooltipEls.forEach(function (el) {
        new bootstrap.Tooltip(el);
    });

    // === Quiz radio visual selection ===
    document.querySelectorAll('.quiz-option input[type="radio"]').forEach(function (radio) {
        radio.addEventListener('change', function () {
            const name = this.name;
            document.querySelectorAll(`input[name="${name}"]`).forEach(function (r) {
                r.closest('.quiz-option').classList.remove('selected');
            });
            this.closest('.quiz-option').classList.add('selected');
        });
    });

    // === Progress bar animation on page load ===
    document.querySelectorAll('.progress-bar[data-width]').forEach(function (bar) {
        setTimeout(function () {
            bar.style.width = bar.dataset.width + '%';
        }, 100);
    });
});

// === Utility: show loading spinner on button click ===
function showLoading(btn, text) {
    btn.disabled = true;
    btn.dataset.originalText = btn.innerHTML;
    btn.innerHTML = `<span class="spinner-border spinner-border-sm me-2"></span>${text || 'Loading...'}`;
}

function hideLoading(btn) {
    btn.disabled = false;
    btn.innerHTML = btn.dataset.originalText || btn.innerHTML;
}

// === CSRF token helper for AJAX ===
function getCsrfToken() {
    return document.querySelector('[name=csrfmiddlewaretoken]')?.value ||
        document.cookie.split('; ')
            .find(row => row.startsWith('csrftoken='))
            ?.split('=')[1] || '';
}

// === Generic AJAX POST helper ===
async function ajaxPost(url, data) {
    const response = await fetch(url, {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json',
            'X-CSRFToken': getCsrfToken()
        },
        body: JSON.stringify(data)
    });
    return response.json();
}

// === Competency chart helper ===
function createCompetencyRadarChart(canvasId, labels, currentData, requiredData) {
    const ctx = document.getElementById(canvasId);
    if (!ctx) return;
    return new Chart(ctx, {
        type: 'radar',
        data: {
            labels: labels,
            datasets: [
                {
                    label: 'Current Score',
                    data: currentData,
                    borderColor: '#1a56db',
                    backgroundColor: 'rgba(26,86,219,0.15)',
                    pointBackgroundColor: '#1a56db',
                },
                {
                    label: 'Required Score',
                    data: requiredData,
                    borderColor: '#e5e7eb',
                    backgroundColor: 'rgba(229,231,235,0.15)',
                    pointBackgroundColor: '#9ca3af',
                    borderDash: [5, 5],
                }
            ]
        },
        options: {
            responsive: true,
            scales: {
                r: {
                    beginAtZero: true,
                    max: 100,
                    ticks: { stepSize: 20, font: { size: 11 } },
                    grid: { color: '#f3f4f6' }
                }
            },
            plugins: { legend: { position: 'top' } }
        }
    });
}
