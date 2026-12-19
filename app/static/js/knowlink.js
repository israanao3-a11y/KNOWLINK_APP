document.addEventListener("DOMContentLoaded", () => {
  if (window.lucide) {
    window.lucide.createIcons();
  }

  // Mobile sidebar toggle
  const toggleBtn = document.getElementById("sidebar-toggle");
  const sidebar = document.getElementById("app-sidebar");
  if (toggleBtn && sidebar) {
    toggleBtn.addEventListener("click", () => {
      sidebar.classList.toggle("open");
    });
  }

  // Animated counters on landing/dashboards
  document.querySelectorAll("[data-count]").forEach((el) => {
    const target = parseFloat(el.dataset.count || "0");
    if (isNaN(target) || target === 0) return;
    const isFloat = String(el.dataset.count).includes(".");
    let current = 0;
    const step = target / 24;
    const timer = setInterval(() => {
      current += step;
      if (current >= target) {
        el.textContent = isFloat ? target.toFixed(1) : Math.round(target);
        clearInterval(timer);
      } else {
        el.textContent = isFloat ? current.toFixed(1) : Math.round(current);
      }
    }, 20);
  });
});
