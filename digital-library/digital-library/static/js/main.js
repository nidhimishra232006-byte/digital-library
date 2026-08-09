/* ==========================================================================
   Athenaeum — main.js
   Handles: dark mode persistence, mobile nav toggle, scroll-reveal animation,
   flash message auto-dismiss, and small UI conveniences.
   ========================================================================== */

(function () {
  "use strict";

  const root = document.documentElement;
  const THEME_KEY = "athenaeum-theme";

  /* ---------------- Dark mode toggle ---------------- */
  function applyTheme(theme) {
    root.setAttribute("data-theme", theme);
    localStorage.setItem(THEME_KEY, theme);
  }

  function initTheme() {
    const saved = localStorage.getItem(THEME_KEY);
    if (saved) {
      applyTheme(saved);
    } else if (window.matchMedia && window.matchMedia("(prefers-color-scheme: light)").matches) {
      applyTheme("light");
    }
  }

  function bindThemeToggle() {
    const btn = document.getElementById("themeToggle");
    if (!btn) return;
    btn.addEventListener("click", () => {
      const next = root.getAttribute("data-theme") === "dark" ? "light" : "dark";
      applyTheme(next);
    });
  }

  /* ---------------- Mobile nav ---------------- */
  function bindMobileNav() {
    const toggle = document.getElementById("navToggle");
    const nav = document.getElementById("mainNav");
    if (!toggle || !nav) return;

    toggle.addEventListener("click", () => {
      const isOpen = nav.classList.toggle("open");
      toggle.setAttribute("aria-expanded", String(isOpen));
    });

    // close menu when a nav link is clicked (mobile)
    nav.querySelectorAll("a").forEach((link) => {
      link.addEventListener("click", () => {
        nav.classList.remove("open");
        toggle.setAttribute("aria-expanded", "false");
      });
    });
  }

  /* ---------------- Scroll reveal ---------------- */
  function initScrollReveal() {
    const targets = document.querySelectorAll(".reveal");
    if (!targets.length) return;

    if (!("IntersectionObserver" in window)) {
      targets.forEach((el) => el.classList.add("is-visible"));
      return;
    }

    const observer = new IntersectionObserver(
      (entries) => {
        entries.forEach((entry) => {
          if (entry.isIntersecting) {
            entry.target.classList.add("is-visible");
            observer.unobserve(entry.target);
          }
        });
      },
      { threshold: 0.12, rootMargin: "0px 0px -40px 0px" }
    );

    targets.forEach((el) => observer.observe(el));
  }

  /* ---------------- Flash message auto-dismiss ---------------- */
  function bindFlashMessages() {
    const stack = document.getElementById("flashStack");
    if (!stack) return;

    function dismiss(flash) {
      flash.style.opacity = "0";
      flash.style.transform = "translateX(30px)";
      setTimeout(() => flash.remove(), 250);
    }

    stack.querySelectorAll(".flash").forEach((flash) => {
      flash.querySelector(".flash-close")?.addEventListener("click", () => dismiss(flash));
      setTimeout(() => {
        if (flash.isConnected) dismiss(flash);
      }, 5000);
    });
  }

  /* ---------------- Filter chip active state (Books page) ---------------- */
  function bindFilterChips() {
    document.querySelectorAll(".filter-row .filter-chip").forEach((chip) => {
      chip.addEventListener("click", (e) => {
        // Let normal navigation happen (chips are <a> tags with query params);
        // this just gives immediate visual feedback before the page reloads.
        document.querySelectorAll(".filter-row .filter-chip").forEach((c) => c.classList.remove("active"));
        chip.classList.add("active");
      });
    });
  }

  /* ---------------- Borrow button micro-interaction ---------------- */
  function bindBorrowButtons() {
    document.querySelectorAll("form.borrow-form").forEach((form) => {
      form.addEventListener("submit", () => {
        const btn = form.querySelector("button");
        if (btn) {
          btn.textContent = "Borrowing…";
          btn.disabled = true;
        }
      });
    });
  }

  document.addEventListener("DOMContentLoaded", () => {
    initTheme();
    bindThemeToggle();
    bindMobileNav();
    initScrollReveal();
    bindFlashMessages();
    bindFilterChips();
    bindBorrowButtons();
  });

  // Apply saved theme immediately (before DOMContentLoaded) to avoid flash of wrong theme
  initTheme();
})();
