
document.addEventListener("DOMContentLoaded", function () {

    // PLANT IMAGE PREVIEW
    const plantImageInput = document.getElementById("plant-image");
    const plantImagePreview = document.getElementById("plant-image-preview");

    let previewURL = null;

    if (plantImageInput && plantImagePreview) {

        plantImageInput.addEventListener("change", function () {

            const file = this.files[0];

            if (previewURL) {
                URL.revokeObjectURL(previewURL);
                previewURL = null;
            }

            if (!file) {
                plantImagePreview.style.display = "none";
                plantImagePreview.removeAttribute("src");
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
                plantImagePreview.style.display = "none";
                plantImagePreview.removeAttribute("src");

                return;
            }

            previewURL = URL.createObjectURL(file);

            plantImagePreview.src = previewURL;
            plantImagePreview.style.display = "block";

        });

    }


    // CLEAR PLANT SEARCH
    const clearSearchButton = document.getElementById("clear-plant-search");
    const plantSearchInput = document.getElementById("plant-search-input");

    if (clearSearchButton && plantSearchInput) {

        clearSearchButton.addEventListener("click", function () {

            plantSearchInput.value = "";
            plantSearchInput.focus();

        });

    }


    // PLANT IMAGE ERROR HANDLING
    document.querySelectorAll(".plant-card img").forEach(function (image) {

        image.addEventListener("error", function () {

            this.style.display = "none";

        });

    });

});
