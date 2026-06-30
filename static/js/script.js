// ==========================
// Common JavaScript
// ==========================

console.log("Smart Inventory System Loaded Successfully");

// Auto Hide Alerts

setTimeout(() => {

    let alerts = document.querySelectorAll(".alert");

    alerts.forEach(alert => {

        alert.style.display = "none";

    });

}, 5000);

// Confirm Logout

function confirmLogout() {

    return confirm("Are you sure you want to logout?");

}