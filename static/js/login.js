// ==========================
// Login JavaScript
// ==========================

const passwordField = document.getElementById("password");

function togglePassword() {

    if (passwordField.type === "password") {

        passwordField.type = "text";

    } else {

        passwordField.type = "password";

    }

}

// Login Validation

const loginForm = document.querySelector("form");

if (loginForm) {

    loginForm.addEventListener("submit", function (e) {

        let username = document.querySelector("[name='username']").value.trim();

        let password = document.querySelector("[name='password']").value.trim();

        if (username === "" || password === "") {

            e.preventDefault();

            alert("Please fill all fields.");

        }

    });

}