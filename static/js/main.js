document.addEventListener("DOMContentLoaded", () => {
    // 1. Tự động ẩn thông báo (toast) sau 4.5 giây và cho phép bấm nút đóng
    const toasts = document.querySelectorAll(".toast");
    toasts.forEach((toast) => {
        const closeBtn = toast.querySelector(".toast-close");
        const dismiss = () => {
            toast.classList.add("is-hiding");
            setTimeout(() => toast.remove(), 260);
        };

        if (closeBtn) {
            closeBtn.addEventListener("click", dismiss);
        }
        setTimeout(dismiss, 4500);
    });

    // 2. Bộ đếm ký tự trực tiếp cho ô nhập nội dung bình luận
    const contentInput = document.getElementById("id_content");
    const counter = document.getElementById("content-counter");
    if (contentInput && counter) {
        const maxLength = contentInput.getAttribute("maxlength") || "1000";
        const updateCounter = () => {
            counter.textContent = `${contentInput.value.length} / ${maxLength}`;
        };
        updateCounter();
        contentInput.addEventListener("input", updateCounter);
    }

    // 3. Nút hiện/ẩn mật khẩu ở trang đăng nhập & đăng ký
    const passwordToggles = document.querySelectorAll(".password-toggle");
    passwordToggles.forEach((btn) => {
        btn.addEventListener("click", () => {
            const targetId = btn.getAttribute("data-target");
            const input = targetId ? document.getElementById(targetId) : null;
            if (!input) {
                return;
            }
            const isPassword = input.type === "password";
            input.type = isPassword ? "text" : "password";
            btn.textContent = isPassword ? "Ẩn" : "Hiện";
        });
    });
});
