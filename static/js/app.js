document.addEventListener('DOMContentLoaded', () => {
    // 1. Auto-dismiss Alert Notifications
    const alerts = document.querySelectorAll('.alert');
    alerts.forEach(alert => {
        // Set timeout to dismiss
        setTimeout(() => {
            dismissAlert(alert);
        }, 5000);

        // Close button click listener
        const closeBtn = alert.querySelector('.alert-close');
        if (closeBtn) {
            closeBtn.addEventListener('click', () => {
                dismissAlert(alert);
            });
        }
    });

    function dismissAlert(alertElement) {
        alertElement.style.animation = 'fadeOut 0.5s ease forwards';
        setTimeout(() => {
            alertElement.remove();
        }, 500);
    }
});
