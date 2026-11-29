(() => {
  "use strict";

  function initNavigation() {
    const navToggle = document.getElementById("mobileNavToggle");
    const navMenu = document.getElementById("primaryNav");
    const navLinks = document.querySelectorAll(".topbar-nav a");
    const floatingCta = document.getElementById("floatingDemoCta");
    const heroEl = document.getElementById("home");

    if (navToggle && navMenu) {
      navToggle.addEventListener("click", () => {
        const isOpen = navMenu.classList.toggle("is-open");
        navToggle.setAttribute("aria-expanded", String(isOpen));
      });
      navLinks.forEach((link) => {
        link.addEventListener("click", () => {
          navMenu.classList.remove("is-open");
          navToggle.setAttribute("aria-expanded", "false");
        });
      });
    }

    const sectionIds = ["home", "how-it-works", "for-vendors", "for-customers", "features", "about"];
    const observed = sectionIds
      .map((id) => document.getElementById(id))
      .filter(Boolean);

    if ("IntersectionObserver" in window && observed.length) {
      const navObserver = new IntersectionObserver(
        (entries) => {
          entries.forEach((entry) => {
            if (!entry.isIntersecting) return;
            const id = entry.target.id;
            navLinks.forEach((a) => {
              const target = (a.getAttribute("href") || "").replace("#", "");
              a.classList.toggle("is-active", target === id);
            });
          });
        },
        { rootMargin: "-25% 0px -60% 0px", threshold: 0.01 }
      );
      observed.forEach((sec) => navObserver.observe(sec));
    }

    if (floatingCta && heroEl && "IntersectionObserver" in window) {
      const ctaObserver = new IntersectionObserver(
        (entries) => {
          entries.forEach((entry) => {
            floatingCta.classList.toggle("is-visible", !entry.isIntersecting);
          });
        },
        { threshold: 0.1 }
      );
      ctaObserver.observe(heroEl);
    }
  }

  function initScrollReveals() {
    const targets = Array.from(document.querySelectorAll(".reveal"));
    if (!targets.length) return;

    // Content is ALWAYS opacity: 1 in CSS so nothing can ever stay invisible.
    // Animations apply only a subtle progressive vertical lift when JS is active.
    const reducedMotion = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
    if (reducedMotion || !("IntersectionObserver" in window)) {
      targets.forEach((el) => el.classList.add("is-revealed"));
      return;
    }

    const revealElement = (el) => {
      el.classList.add("is-revealed");
    };

    const revealVisibleOrPassed = () => {
      const horizon = window.innerHeight * 1.15;
      targets.forEach((el) => {
        if (el.classList.contains("is-revealed")) return;
        const rect = el.getBoundingClientRect();
        if (rect.top <= horizon) {
          revealElement(el);
        }
      });
    };

    targets.forEach((el) => el.classList.add("reveal-ready"));
    revealVisibleOrPassed();

    const observer = new IntersectionObserver(
      (entries) => {
        entries.forEach((entry) => {
          if (entry.isIntersecting) {
            revealElement(entry.target);
            observer.unobserve(entry.target);
          }
        });
      },
      { threshold: 0.02, rootMargin: "120px 0px 120px 0px" }
    );
    targets.forEach((el) => {
      if (!el.classList.contains("is-revealed")) {
        observer.observe(el);
      }
    });

    // Guarantee fast scrolls, anchor jumps, and full-page captures settle immediately
    window.addEventListener("scroll", revealVisibleOrPassed, { passive: true });
    window.addEventListener("hashchange", () => {
      targets.forEach(revealElement);
    });
    document.querySelectorAll('a[href^="#"]').forEach((anchor) => {
      anchor.addEventListener("click", () => {
        targets.forEach(revealElement);
      });
    });
  }

  function initSubtleParallax() {
    const reducedMotion = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
    if (reducedMotion) return;

    const heroVisual = document.getElementById("heroVisualParallax");
    let ticking = false;

    window.addEventListener(
      "scroll",
      () => {
        if (ticking) return;
        ticking = true;
        window.requestAnimationFrame(() => {
          const y = window.scrollY;
          if (heroVisual && y < 900) {
            heroVisual.style.transform = `translate3d(0, ${Math.min(20, y * 0.03)}px, 0)`;
          }
          ticking = false;
        });
      },
      { passive: true }
    );
  }

  window.KuralAnimations = {
    init() {
      initNavigation();
      initScrollReveals();
      initSubtleParallax();
    },
  };
})();
