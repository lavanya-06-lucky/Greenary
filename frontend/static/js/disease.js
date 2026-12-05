
document.addEventListener("DOMContentLoaded", function () {

    const fileInput = document.getElementById("leaf-image");
    const uploadButton = document.getElementById("uploadLeafButton");

    const cameraButton = document.getElementById("openCameraButton");
    const closeCameraButton = document.getElementById("closeCameraButton");
    const captureButton = document.getElementById("capturePhotoButton");

    const cameraArea = document.getElementById("liveCameraArea");
    const video = document.getElementById("cameraVideo");
    const canvas = document.getElementById("cameraCanvas");

    const previewImage = document.getElementById("preview-image");
    const detectButton = document.getElementById("detectButton");

    let cameraStream = null;
    let previewURL = null;

    // OPEN FILE UPLOAD
    uploadButton.addEventListener("click", function () {
        fileInput.click();
    });

    // SHOW IMAGE PREVIEW
    function showPreview(imageURL) {

        if (previewURL) {
            URL.revokeObjectURL(previewURL);
        }

        previewURL = imageURL;
        previewImage.src = imageURL;
        previewImage.style.display = "block";
        detectButton.disabled = false;
    }

    // SELECT FILE
    fileInput.addEventListener("change", function () {

        const file = fileInput.files[0];

        if (!file) return;

        if (!["image/jpeg", "image/png"].includes(file.type)) {
            alert("Please select a JPG, JPEG or PNG image.");
            fileInput.value = "";
            detectButton.disabled = true;
            return;
        }

        stopCamera();
        showPreview(URL.createObjectURL(file));
    });

    // OPEN CAMERA
    cameraButton.addEventListener("click", async function () {

        try {

            if (!navigator.mediaDevices ||
                !navigator.mediaDevices.getUserMedia) {
                alert("Camera is not supported in this browser.");
                return;
            }

            stopCamera();

            cameraStream = await navigator.mediaDevices.getUserMedia({
                video: { facingMode: "environment" },
                audio: false
            });

            video.srcObject = cameraStream;
            cameraArea.classList.add("active");

            await video.play();

        } catch (error) {

            console.error(error);
            alert("Camera permission denied or camera is unavailable. Please allow camera access.");

        }
    });

    // STOP CAMERA
    function stopCamera() {

        if (cameraStream) {
            cameraStream.getTracks().forEach(function (track) {
                track.stop();
            });

            cameraStream = null;
        }

        video.srcObject = null;
        cameraArea.classList.remove("active");
    }

    closeCameraButton.addEventListener("click", stopCamera);

    // CAPTURE PHOTO
    captureButton.addEventListener("click", function () {

        if (!cameraStream) return;

        const width = video.videoWidth;
        const height = video.videoHeight;

        if (!width || !height) {
            alert("Camera is not ready. Please wait.");
            return;
        }

        canvas.width = width;
        canvas.height = height;

        const context = canvas.getContext("2d");
        context.drawImage(video, 0, 0, width, height);

        canvas.toBlob(function (blob) {

            if (!blob) {
                alert("Unable to capture photo. Please try again.");
                return;
            }

            const capturedFile = new File(
                [blob],
                "captured-leaf.jpg",
                { type: "image/jpeg" }
            );

            const dataTransfer = new DataTransfer();
            dataTransfer.items.add(capturedFile);

            fileInput.files = dataTransfer.files;

            showPreview(URL.createObjectURL(capturedFile));

            stopCamera();

        }, "image/jpeg", 0.92);
    });

    // STOP CAMERA WHEN PAGE IS CLOSED
    window.addEventListener("beforeunload", stopCamera);

    // CLEAN UP OLD PREVIEW URL
    window.addEventListener("beforeunload", function () {
        if (previewURL) {
            URL.revokeObjectURL(previewURL);
        }
    });

});
