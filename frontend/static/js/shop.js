
document.addEventListener("DOMContentLoaded", function () {

    // PRODUCT IMAGE PREVIEW
    const productImageInput = document.getElementById("product-image");
    const productImagePreview = document.getElementById("product-image-preview");

    if (productImageInput && productImagePreview) {

        productImageInput.addEventListener("change", function () {

            const file = this.files[0];

            if (!file) {
                productImagePreview.style.display = "none";
                return;
            }

            if (!file.type.startsWith("image/")) {
                alert("Please select a valid product image.");
                this.value = "";
                productImagePreview.style.display = "none";
                return;
            }

            const imageURL = URL.createObjectURL(file);

            productImagePreview.src = imageURL;
            productImagePreview.style.display = "block";
        });
    }


    // QUANTITY INCREASE AND DECREASE
    const quantityInput = document.getElementById("quantity");
    const increaseButton = document.getElementById("increase-quantity");
    const decreaseButton = document.getElementById("decrease-quantity");

    if (quantityInput) {

        if (increaseButton) {
            increaseButton.addEventListener("click", function () {

                const currentValue = parseInt(quantityInput.value) || 1;
                const maximum = parseInt(quantityInput.max) || 99;

                if (currentValue < maximum) {
                    quantityInput.value = currentValue + 1;
                }
            });
        }

        if (decreaseButton) {
            decreaseButton.addEventListener("click", function () {

                const currentValue = parseInt(quantityInput.value) || 1;

                if (currentValue > 1) {
                    quantityInput.value = currentValue - 1;
                }
            });
        }

        quantityInput.addEventListener("change", function () {

            const minimum = parseInt(this.min) || 1;
            const maximum = parseInt(this.max) || 99;

            let value = parseInt(this.value) || minimum;

            value = Math.max(minimum, Math.min(value, maximum));

            this.value = value;
        });
    }


    // PRODUCT IMAGE ERROR HANDLING
    document.querySelectorAll(".product-card img, .product-details-image img")
        .forEach(function (image) {

            image.addEventListener("error", function () {
                this.style.display = "none";
            });

        });

document.addEventListener("DOMContentLoaded", function () {

    // PRODUCT IMAGE PREVIEW
    const productImageInput = document.getElementById("product-image");
    const productImagePreview = document.getElementById("product-image-preview");

    let previewURL = null;

    if (productImageInput && productImagePreview) {

        productImageInput.addEventListener("change", function () {

            const file = this.files[0];

            if (previewURL) {
                URL.revokeObjectURL(previewURL);
                previewURL = null;
            }

            if (!file) {
                productImagePreview.style.display = "none";
                productImagePreview.removeAttribute("src");
                return;
            }

            const allowedTypes = [
                "image/jpeg",
                "image/png",
                "image/webp"
            ];

            if (!allowedTypes.includes(file.type)) {

                alert("Please upload JPG, PNG or WEBP image only.");

                this.value = "";
                productImagePreview.style.display = "none";
                productImagePreview.removeAttribute("src");

                return;
            }

            previewURL = URL.createObjectURL(file);

            productImagePreview.src = previewURL;
            productImagePreview.style.display = "block";

        });

    }


    // QUANTITY INCREASE AND DECREASE
    const quantityInput = document.getElementById("quantity");
    const increaseButton = document.getElementById("increase-quantity");
    const decreaseButton = document.getElementById("decrease-quantity");

    if (quantityInput) {

        if (increaseButton) {

            increaseButton.addEventListener("click", function () {

                const currentValue = parseInt(quantityInput.value) || 1;
                const maximum = parseInt(quantityInput.max) || 99;

                if (currentValue < maximum) {
                    quantityInput.value = currentValue + 1;
                }

            });

        }


        if (decreaseButton) {

            decreaseButton.addEventListener("click", function () {

                const currentValue = parseInt(quantityInput.value) || 1;

                if (currentValue > 1) {
                    quantityInput.value = currentValue - 1;
                }

            });

        }


        quantityInput.addEventListener("change", function () {

            const minimum = parseInt(this.min) || 1;
            const maximum = parseInt(this.max) || 99;

            let value = parseInt(this.value) || minimum;

            value = Math.max(minimum, Math.min(value, maximum));

            this.value = value;

        });

    }


    // PRODUCT IMAGE ERROR HANDLING
    document.querySelectorAll(".product-card img, .product-details-image img")
        .forEach(function (image) {

            image.addEventListener("error", function () {
                this.style.display = "none";
            });

        });


    // ADD TO CART VALIDATION
    document.querySelectorAll(".add-to-cart-form").forEach(function (form) {

        form.addEventListener("submit", function (event) {

            const quantity = form.querySelector('input[name="quantity"]');

            if (!quantity) {
                return;
            }

            const value = Number(quantity.value);
            const maximum = Number(quantity.max) || 99;

            if (!Number.isInteger(value) || value < 1 || value > maximum) {

                event.preventDefault();

                alert("Please enter a valid product quantity.");

                quantity.focus();

            }

        });

    });

});


    // ADD TO CART VALIDATION
    document.querySelectorAll(".add-to-cart-form").forEach(function (form) {

        form.addEventListener("submit", function (event) {

            const quantity = form.querySelector('input[name="quantity"]');

            if (quantity) {

                const value = parseInt(quantity.value);

                if (!value || value < 1) {
                    event.preventDefault();
                    alert("Please enter a valid quantity.");
                }
            }

        });

    });

});
