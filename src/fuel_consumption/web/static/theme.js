(() => {
    const key = "fuel-theme";
    const root = document.documentElement;
    function apply(theme) {
        root.dataset.bsTheme = theme;
        document.getElementById("theme")?.setAttribute("aria-pressed", String(theme === "dark"));
    }

    function restore() {
        let theme = matchMedia("(prefers-color-scheme: dark)").matches ? "dark" : "light";
        try {
            theme = localStorage.getItem(key) || theme;
        } catch {
            // The browser can restrict storage in private windows.
        }
        apply(theme);
    }

    restore();
    document.addEventListener("DOMContentLoaded", () => {
        restore();
        document.getElementById("theme").addEventListener("click", () => {
            const theme = root.dataset.bsTheme === "dark" ? "light" : "dark";
            apply(theme);
            try {
                localStorage.setItem(key, theme);
            } catch {
                // Keep the selected theme for this page.
            }
        });
    });
    window.addEventListener("storage", restore);
    window.addEventListener("pageshow", restore);
})();
