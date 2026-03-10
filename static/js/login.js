(function () {
    const form = document.getElementById("loginForm");
    const email = document.getElementById("email");
    const password = document.getElementById("password");
    const loginBtn = document.getElementById("loginBtn");

    if (!form || !email || !password || !loginBtn) {
        return;
    }

    function validate() {
        const valid = email.value.trim().length > 0 && password.value.trim().length > 0;
        loginBtn.disabled = !valid;
    }

    email.addEventListener("input", validate);
    password.addEventListener("input", validate);
    form.addEventListener("submit", validate);
    validate();
})();
