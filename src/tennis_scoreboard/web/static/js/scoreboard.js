(() => {
    "use strict";

    const reduceMotion = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
    const CELL_SELECTOR = "[data-player][data-kind]";

    const cellKey = (c) => `${c.dataset.player}:${c.dataset.kind}`;

    function snapshot(root) {
        return new Map(
            [...root.querySelectorAll(CELL_SELECTOR)].map((c) => [
                cellKey(c),
                c.textContent.trim(),
            ])
        );
    }

    function markChanges(oldRoot, newRoot) {
        const before = snapshot(oldRoot);
        newRoot.querySelectorAll(CELL_SELECTOR).forEach((c) => {
            if (before.get(cellKey(c)) !== c.textContent.trim()) {
                c.classList.add("is-changed");
            }
        });
    }

    function trophyRain() {
        if (reduceMotion) return;
        const emojis = ["🏆", "🎾", "🏆", "✨", "🏆", "🎉"];
        for (let i = 0; i < 30; i++) {
            const el = document.createElement("span");
            el.className = "confetti-piece";
            el.textContent = emojis[Math.floor(Math.random() * emojis.length)];
            el.style.left = Math.random() * 100 + "vw";
            el.style.animationDuration = 2.2 + Math.random() * 1.8 + "s";
            el.style.animationDelay = Math.random() * 0.6 + "s";
            document.body.appendChild(el);
            el.addEventListener("animationend", () => el.remove(), { once: true });
        }
    }

    function celebrateOnce(board) {
        if (board.dataset.status !== "finished") return;
        const key = `celebrated:${board.dataset.uuid}`;
        try {
            if (sessionStorage.getItem(key)) return;
            sessionStorage.setItem(key, "1");
        } catch (_) {

        }
        trophyRain();
    }

    document.addEventListener("DOMContentLoaded", () => {
        const board = document.querySelector("[data-scoreboard]");
        if (board) celebrateOnce(board);
    });

    let busy = false;

    document.addEventListener("submit", async (e) => {
        const form = e.target.closest("[data-score-form]");
        if (!form) return;

        e.preventDefault();
        if (busy) return;

        const board = document.querySelector("[data-scoreboard]");
        if (!board) return;

        busy = true;
        board.querySelectorAll('button[type="submit"]').forEach((b) => (b.disabled = true));

        try {
            const body = new URLSearchParams(new FormData(form));

            const res = await fetch(form.action, {
                method: "POST",
                body,
                headers: {
                    "Content-Type": "application/x-www-form-urlencoded",
                    "X-Requested-With": "fetch",
                },
            });

            if (!res.ok) throw new Error(`HTTP ${res.status}`);

            const html = await res.text();
            const doc = new DOMParser().parseFromString(html, "text/html");
            const next = doc.querySelector("[data-scoreboard]");
            if (!next) throw new Error("No scoreboard in response");

            markChanges(board, next);
            board.innerHTML = next.innerHTML;
            board.dataset.status = next.dataset.status;

            celebrateOnce(board);
        } catch (err) {
            form.submit();
            return;
        } finally {
            busy = false;
        }
    });
})();