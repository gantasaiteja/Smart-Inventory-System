// ==========================
// Register JavaScript
// ==========================

const registerForm = document.querySelector("form");

if (registerForm) {

    registerForm.addEventListener("submit", function (e) {

        let fullname = document.querySelector("[name='full_name']").value.trim();

        let email = document.querySelector("[name='email']").value.trim();

        let phone = document.querySelector("[name='phone']").value.trim();

        let username = document.querySelector("[name='username']").value.trim();

        let password = document.querySelector("#password").value;

        let confirmPassword = document.querySelector("#confirmPassword").value;

        if (
            fullname === "" ||
            email === "" ||
            phone === "" ||
            username === ""
        ) {

            e.preventDefault();

            alert("Please fill all required fields.");

            return;

        }

        if (password.length < 6) {

            e.preventDefault();

            alert("Password must contain at least 6 characters.");

            return;

        }

        if (password !== confirmPassword) {

            e.preventDefault();

            alert("Passwords do not match.");

            return;

        }

    });

}