// Smart Student Attendance System - UI helpers
document.addEventListener('DOMContentLoaded', function () {
  // Lucide icons
  if (window.lucide) { window.lucide.createIcons(); }

  // Sidebar toggle (mobile)
  const toggle = document.getElementById('sidebarToggle');
  const sidebar = document.getElementById('sidebar');
  const overlay = document.getElementById('sidebarOverlay');
  function closeSidebar() {
    if (sidebar) sidebar.classList.remove('show');
    if (overlay) overlay.classList.remove('show');
  }
  if (toggle && sidebar) {
    toggle.addEventListener('click', function () {
      sidebar.classList.toggle('show');
      if (overlay) overlay.classList.toggle('show');
    });
  }
  if (overlay) overlay.addEventListener('click', closeSidebar);

  // Auto-dismiss alerts
  document.querySelectorAll('.alert-auto-dismiss').forEach(function (el) {
    setTimeout(function () {
      if (window.bootstrap && bootstrap.Alert) {
        const a = bootstrap.Alert.getOrCreateInstance(el);
        a.close();
      }
    }, 5000);
  });

  // Confirm delete/cancel actions
  document.querySelectorAll('form[data-confirm]').forEach(function (form) {
    form.addEventListener('submit', function (e) {
      if (!confirm(form.getAttribute('data-confirm'))) e.preventDefault();
    });
  });

  // "Mark all present" helper on attendance page
  const markAllBtn = document.getElementById('markAllPresent');
  if (markAllBtn) {
    markAllBtn.addEventListener('click', function () {
      document.querySelectorAll('select.attendance-status').forEach(function (sel) {
        sel.value = 'PRESENT';
      });
    });
  }
  const markAllAbsentBtn = document.getElementById('markAllAbsent');
  if (markAllAbsentBtn) {
    markAllAbsentBtn.addEventListener('click', function () {
      document.querySelectorAll('select.attendance-status').forEach(function (sel) {
        sel.value = 'ABSENT';
      });
    });
  }

  // Print button
  document.querySelectorAll('[data-print]').forEach(function (btn) {
    btn.addEventListener('click', function () { window.print(); });
  });
});
