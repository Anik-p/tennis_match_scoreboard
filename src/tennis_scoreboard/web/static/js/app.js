document.addEventListener("DOMContentLoaded", () => {
    const toggle = document.querySelector(".nav-toggle");
    const links = document.getElementById("nav-links");
    if (!toggle || !links) return;

    const setOpen = (open) => {
        links.classList.toggle("active", open);
        toggle.setAttribute("aria-expanded", String(open));
    };

    toggle.addEventListener("click", () => {
        setOpen(!links.classList.contains("active"));
    });

    document.addEventListener("keydown", (e) => {
        if (e.key === "Escape") setOpen(false);
    });

    document.addEventListener("click", (e) => {
        if (!e.target.closest(".nav") && links.classList.contains("active")) {
            setOpen(false);
        }
    });

    links.addEventListener("click", (e) => {
        if (e.target.closest("a")) setOpen(false);
    });
});