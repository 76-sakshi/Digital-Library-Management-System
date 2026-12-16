const registerForm = document.getElementById("registerForm");

const enrollmentInput = document.getElementById("enrollment");
const enrollmentError = document.getElementById("enrollmentError");

const phoneInput = document.getElementById("phone");
const phoneError = document.getElementById("phoneError");

const passwordInput = document.getElementById("password");
const confirmPasswordInput =
    document.getElementById("confirmPassword");

const passwordError =
    document.getElementById("passwordError");


// =================================
// USER TYPE
// =================================

function getUserType() {

    const selected =
        document.querySelector(
            'input[name="user_type"]:checked'
        );

    return selected ? selected.value : "student";
}


// =================================
// ENROLLMENT VALIDATION
// =================================

function validateEnrollment() {

    const value = enrollmentInput.value.trim();

    const userType = getUserType();

    let requiredLength = 12;

    if (userType === "teacher") {
        requiredLength = 14;
    }

    if (!/^\d+$/.test(value)) {

        enrollmentError.textContent =
            "Invalid enrollment number.";

        return false;
    }

    if (value.length !== requiredLength) {

        enrollmentError.textContent =
            "Invalid enrollment number.";

        return false;
    }

    enrollmentError.textContent = "";

    return true;
}


// =================================
// PHONE VALIDATION
// =================================

function validatePhone() {

    const value = phoneInput.value.trim();

    if (!/^\d{10}$/.test(value)) {

        phoneError.textContent =
            "Invalid phone number.";

        return false;
    }

    phoneError.textContent = "";

    return true;
}


// =================================
// PASSWORD MATCH
// =================================

function validatePassword() {

    if (
        confirmPasswordInput.value &&
        passwordInput.value !== confirmPasswordInput.value
    ) {

        passwordError.textContent =
            "Passwords do not match.";

        return false;
    }

    passwordError.textContent = "";

    return true;
}


// =================================
// ONLY NUMBERS
// =================================

enrollmentInput.addEventListener("input", function () {

    this.value = this.value.replace(/\D/g, "");

    validateEnrollment();

});


phoneInput.addEventListener("input", function () {

    this.value = this.value.replace(/\D/g, "");

    validatePhone();

});


// =================================
// USER TYPE CHANGE
// =================================

document
    .querySelectorAll('input[name="user_type"]')
    .forEach(function (radio) {

        radio.addEventListener("change", function () {

            enrollmentInput.value = "";

            enrollmentError.textContent = "";

            validateEnrollment();

        });

    });


// =================================
// PASSWORD
// =================================

passwordInput.addEventListener(
    "input",
    validatePassword
);

confirmPasswordInput.addEventListener(
    "input",
    validatePassword
);


// =================================
// SHOW / HIDE PASSWORD
// =================================

function togglePassword(inputId, button) {

    const input =
        document.getElementById(inputId);

    if (input.type === "password") {

        input.type = "text";

        button.textContent = "🙈";

    } else {

        input.type = "password";

        button.textContent = "👁";

    }
}


// =================================
// FORM SUBMIT
// =================================

registerForm.addEventListener(
    "submit",
    function (event) {

        const enrollmentValid =
            validateEnrollment();

        const phoneValid =
            validatePhone();

        const passwordValid =
            validatePassword();


        if (
            !enrollmentValid ||
            !phoneValid ||
            !passwordValid
        ) {

            event.preventDefault();

            return;
        }

    }
);