// ==========================
// Dashboard JavaScript
// ==========================

console.log("Dashboard Loaded");

// Highlight Sidebar Menu

const menuItems = document.querySelectorAll(".sidebar a");

menuItems.forEach(item => {

    item.addEventListener("click", function () {

        menuItems.forEach(link => {

            link.classList.remove("active");

        });

        this.classList.add("active");

    });

});

// Welcome Message

window.onload = function () {

    console.log("Welcome to Smart Inventory Dashboard");

};