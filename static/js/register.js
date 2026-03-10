(function () {
    const form = document.getElementById("registerForm");
    if (!form) {
        return;
    }

    const email = document.getElementById("email");
    const password = document.getElementById("password");
    const confirmPassword = document.getElementById("confirmPassword");
    const togglePassword = document.getElementById("togglePassword");
    const registerBtn = document.getElementById("registerBtn");

    const emailHint = document.getElementById("emailHint");
    const passwordHint = document.getElementById("passwordHint");
    const confirmHint = document.getElementById("confirmHint");
    const strengthBar = document.getElementById("passwordStrengthBar");

    function setHint(element, message, tone) {
        element.textContent = message;
        element.className = "form-hint";
        if (tone) {
            element.classList.add(tone);
        }
    }

    function evaluatePassword(value) {
        let score = 0;
        if (value.length >= 8) score += 1;
        if (/[A-Z]/.test(value)) score += 1;
        if (/[a-z]/.test(value)) score += 1;
        if (/\d/.test(value)) score += 1;
        if (/[^A-Za-z0-9]/.test(value)) score += 1;

        const percent = Math.min(score * 20, 100);
        strengthBar.style.width = `${percent}%`;

        if (!value.length) {
            strengthBar.style.backgroundColor = "#cbd5e1";
            setHint(passwordHint, "Use 8+ characters with uppercase, lowercase, number, and symbol.", "");
            return false;
        }

        if (score <= 2) {
            strengthBar.style.backgroundColor = "#dc2626";
            setHint(passwordHint, "Weak password. Add more variety.", "error");
            return false;
        }

        if (score <= 3) {
            strengthBar.style.backgroundColor = "#d97706";
            setHint(passwordHint, "Good start. Add symbols or uppercase for stronger security.", "warning");
            return true;
        }

        strengthBar.style.backgroundColor = "#16a34a";
        setHint(passwordHint, "Strong password.", "success");
        return true;
    }

    function validateConfirmPassword() {
        if (!confirmPassword.value) {
            setHint(confirmHint, "", "");
            return false;
        }

        if (confirmPassword.value !== password.value) {
            setHint(confirmHint, "Passwords do not match.", "error");
            return false;
        }

        setHint(confirmHint, "Passwords match.", "success");
        return true;
    }

    function validateEmail() {
        if (!email.value) {
            setHint(emailHint, "", "");
            return false;
        }

        const emailRegex = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;
        if (!emailRegex.test(email.value)) {
            setHint(emailHint, "Enter a valid email address.", "error");
            return false;
        }

        setHint(emailHint, "Looks good.", "success");
        return true;
    }

    function updateSubmitState() {
        const ok = validateEmail() && evaluatePassword(password.value) && validateConfirmPassword();
        registerBtn.disabled = !ok;
    }

    togglePassword.addEventListener("click", function () {
        const isHidden = password.type === "password";
        password.type = isHidden ? "text" : "password";
        confirmPassword.type = isHidden ? "text" : "password";
        togglePassword.innerHTML = `<i class="bi ${isHidden ? "bi-eye-slash" : "bi-eye"}"></i>`;
    });

    email.addEventListener("input", updateSubmitState);
    password.addEventListener("input", updateSubmitState);
    confirmPassword.addEventListener("input", updateSubmitState);

    form.addEventListener("submit", function (event) {
        updateSubmitState();
        if (registerBtn.disabled) {
            event.preventDefault();
        }
    });

    updateSubmitState();
})();
