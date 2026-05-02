// ── Cart Utilities (localStorage) ────────────────────────────────────────────

function getCart() {
    try {
        return JSON.parse(localStorage.getItem('foodie_cart') || '[]');
    } catch { return []; }
}

function saveCart(cart) {
    localStorage.setItem('foodie_cart', JSON.stringify(cart));
    updateNavCount();
}

function updateNavCount() {
    const cart = getCart();
    const total = cart.reduce((s, i) => s + i.quantity, 0);
    const badge = document.getElementById('nav-cart-count');
    if (badge) badge.textContent = total;
}

// Run on every page load
document.addEventListener('DOMContentLoaded', updateNavCount);

// Auto-dismiss flash messages
document.addEventListener('DOMContentLoaded', () => {
    document.querySelectorAll('.flash').forEach(el => {
        setTimeout(() => {
            el.style.transition = 'opacity 0.5s';
            el.style.opacity = '0';
            setTimeout(() => el.remove(), 500);
        }, 4000);
    });
});
