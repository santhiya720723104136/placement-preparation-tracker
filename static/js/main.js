// Sidebar toggle
function toggleSidebar() {
    const sidebar = document.getElementById('sidebar');
    const overlay = document.getElementById('overlay');
    sidebar.classList.toggle('open');
    overlay.classList.toggle('open');
}
function closeSidebar() {
    document.getElementById('sidebar').classList.remove('open');
    document.getElementById('overlay').classList.remove('open');
}

// Close sidebar on resize if desktop
window.addEventListener('resize', () => {
    if (window.innerWidth > 768) closeSidebar();
});

// Auto-dismiss alerts
document.querySelectorAll('.alert').forEach(el => {
    setTimeout(() => el.style.opacity = '0', 3000);
    setTimeout(() => el.remove(), 3500);
});

// Animate stat values on load
function animateCounters() {
    document.querySelectorAll('.stat-value').forEach(el => {
        const text = el.textContent.trim();
        const num = parseFloat(text.replace(/[^0-9.]/g, ''));
        if (isNaN(num) || num === 0) return;
        const suffix = text.replace(/[0-9.]/g, '');
        let start = 0;
        const duration = 800;
        const step = (num / duration) * 16;
        const interval = setInterval(() => {
            start = Math.min(start + step, num);
            el.textContent = (Number.isInteger(num) ? Math.round(start) : start.toFixed(1)) + suffix;
            if (start >= num) clearInterval(interval);
        }, 16);
    });
}

// Animate progress bars
function animateProgress() {
    document.querySelectorAll('.progress-fill').forEach(el => {
        const target = el.style.width;
        el.style.width = '0';
        requestAnimationFrame(() => {
            requestAnimationFrame(() => {
                el.style.transition = 'width 0.8s cubic-bezier(.4,0,.2,1)';
                el.style.width = target;
            });
        });
    });
}

document.addEventListener('DOMContentLoaded', () => {
    animateCounters();
    animateProgress();
});
