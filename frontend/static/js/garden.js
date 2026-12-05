
document.addEventListener("DOMContentLoaded", function () {

    // REMINDER DATE VALIDATION
    const reminderDate = document.getElementById("reminder-date");

    if (reminderDate) {

        const today = new Date();

        const year = today.getFullYear();
        const month = String(today.getMonth() + 1).padStart(2, "0");
        const day = String(today.getDate()).padStart(2, "0");

        reminderDate.min = `${year}-${month}-${day}`;

    }


    // REMINDER FORM VALIDATION
    const reminderForm = document.getElementById("reminder-form");

    if (reminderForm) {

        reminderForm.addEventListener("submit", function (event) {

            const title = document.getElementById("reminder-title");
            const date = document.getElementById("reminder-date");

            if (title && !title.value.trim()) {

                event.preventDefault();

                alert("Please enter a reminder title.");

                title.focus();

                return;

            }


            if (date && !date.value) {

                event.preventDefault();

                alert("Please select a reminder date.");

                date.focus();

                return;

            }


            if (date && date.value < reminderDate.min) {

                event.preventDefault();

                alert("Reminder date cannot be in the past.");

                date.focus();

            }

        });

    }


    // DELETE REMINDER CONFIRMATION
    document.querySelectorAll(".delete-reminder-form").forEach(function (form) {

        form.addEventListener("submit", function (event) {

            const confirmed = confirm(
                "Are you sure you want to delete this reminder?"
            );

            if (!confirmed) {
                event.preventDefault();
            }

        });

    });


    // REMOVE GARDEN PLANT CONFIRMATION
    document.querySelectorAll(".remove-garden-plant-form").forEach(function (form) {

        form.addEventListener("submit", function (event) {

            const confirmed = confirm(
                "Are you sure you want to remove this plant from your garden?"
            );

            if (!confirmed) {
                event.preventDefault();
            }

        });

    });


    // COMPLETE REMINDER CONFIRMATION
    document.querySelectorAll(".complete-reminder-form").forEach(function (form) {

        form.addEventListener("submit", function (event) {

            const confirmed = confirm(
                "Mark this reminder as completed?"
            );

            if (!confirmed) {
                event.preventDefault();
            }

        });

    });

});
