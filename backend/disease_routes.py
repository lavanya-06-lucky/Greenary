
import os
import re

from flask import Blueprint, render_template, request, flash
from dotenv import load_dotenv
from google import genai
from google.genai import types
from markupsafe import escape


load_dotenv()

disease_bp = Blueprint("disease", __name__, url_prefix="/disease")

api_key = os.getenv("GEMINI_API_KEY")

client = genai.Client(api_key=api_key) if api_key else None

MODEL_NAME = "gemini-3.5-flash-lite"


# CHECK IMAGE EXTENSION
def allowed_file(filename):
    return (
        "." in filename
        and filename.rsplit(".", 1)[1].lower() in {"jpg", "jpeg", "png"}
    )


# FORMAT GEMINI RESPONSE INTO HTML CARDS
def format_ai_response(text):

    sections = []

    current_title = "Plant Analysis"
    current_items = []

    def save_section():

        nonlocal current_items, current_title

        if current_items:

            content = "".join(
                f"<li>{escape(item)}</li>"
                for item in current_items
            )

            sections.append(
                f"""
                <div class="ai-result-card">
                    <h3>{escape(current_title)}</h3>
                    <ul>{content}</ul>
                </div>
                """
            )

        current_items = []

    text = re.sub(r"\r\n?", "\n", text)

    # Split inline numbered headings
    text = re.sub(
        r"(?<!\n)\s+(?=\d+\.\s*\*{0,2}(?:Plant Name|Plant Health Status|Possible Disease Name|Visible Symptoms|Possible Causes|Recommended Treatment|Watering and Sunlight Advice|Prevention Tips))",
        "\n",
        text,
        flags=re.IGNORECASE
    )

    # Split inline bullet points
    text = re.sub(r"\s+\*\s+(?=[A-Z])", "\n* ", text)

    # Remove markdown bold and italic symbols
    text = re.sub(r"\*\*(.*?)\*\*", r"\1", text)
    text = re.sub(r"(?<!\*)\*([^*]+)\*(?!\*)", r"\1", text)

    for raw_line in text.split("\n"):

        line = raw_line.strip()

        if not line:
            continue

        # Remove markdown heading symbols
        line = re.sub(r"^#{1,6}\s*", "", line)

        # Numbered section heading
        numbered = re.match(
            r"^\d+\.\s*(.+?)\s*:\s*(.*)$",
            line
        )

        if numbered:

            save_section()

            current_title = numbered.group(1).strip()

            remaining = numbered.group(2).strip()

            if remaining:
                current_items.append(remaining)

            continue

        # Normal section heading
        heading = re.match(
            r"^(Plant Name|Plant Health Status|Possible Disease Name|Visible Symptoms|Possible Causes|Recommended Treatment|Watering and Sunlight Advice|Prevention Tips)\s*:\s*(.*)$",
            line,
            flags=re.IGNORECASE
        )

        if heading:

            save_section()

            current_title = heading.group(1).strip()

            remaining = heading.group(2).strip()

            if remaining:
                current_items.append(remaining)

            continue

        # Bullet point
        bullet = re.match(r"^[*•\-]\s*(.+)$", line)

        if bullet:

            current_items.append(
                bullet.group(1).strip()
            )

        else:

            current_items.append(line)

    save_section()

    return "".join(sections)


# DISEASE DETECTION PAGE
@disease_bp.route("/", methods=["GET"])
def disease_detection_page():

    return render_template("disease_detection.html")


# GEMINI IMAGE ANALYSIS
@disease_bp.route("/predict", methods=["POST"])
def predict_disease():

    image = request.files.get("leaf_image")

    if not image or image.filename == "":
        flash("Please select a plant image.", "danger")
        return render_template("disease_detection.html")

    if not allowed_file(image.filename):
        flash("Please upload JPG, JPEG or PNG images only.", "danger")
        return render_template("disease_detection.html")

    image_bytes = image.read()

    if not image_bytes:
        flash("Selected image is empty.", "danger")
        return render_template("disease_detection.html")

    if len(image_bytes) > 8 * 1024 * 1024:
        flash("Image size must be below 8 MB.", "danger")
        return render_template("disease_detection.html")

    if not client:
        flash("Gemini API key not found. Check your .env file.", "danger")
        return render_template("disease_detection.html")

    mime_type = image.mimetype

    if mime_type not in ["image/jpeg", "image/png"]:
        flash("Invalid image format.", "danger")
        return render_template("disease_detection.html")

    prompt = """
    You are Greenary AI, a plant health assistant.

    Carefully analyze the uploaded plant image.

    Return your response using EXACTLY these sections:

    1. Plant Name:
    - Give the plant name or say uncertain.

    2. Plant Health Status:
    - Healthy, unhealthy or uncertain.

    3. Possible Disease Name:
    - Give the possible disease or say uncertain.

    4. Visible Symptoms:
    - Symptom one.
    - Symptom two.

    5. Possible Causes:
    - Cause one.
    - Cause two.

    6. Recommended Treatment:
    - Treatment one.
    - Treatment two.

    7. Watering and Sunlight Advice:
    - Watering advice.
    - Sunlight advice.

    8. Prevention Tips:
    - Prevention one.
    - Prevention two.

    IMPORTANT RULES:

    - Put every section on a separate line.
    - Use bullet points for all details.
    - Do not combine everything into one paragraph.
    - Use simple English.
    - Keep points short and understandable.
    - Do not invent plant names or diseases.
    - Mention uncertainty if the image is unclear.
    - Do not invent confidence percentages.
    - Do not claim a confirmed diagnosis from one image.
    - If the image does not contain a plant, explain that a plant image is required.
    """

    try:

        image_part = types.Part.from_bytes(
            data=image_bytes,
            mime_type=mime_type
        )

        response = client.models.generate_content(
            model=MODEL_NAME,
            contents=[prompt, image_part]
        )

        result = response.text

        if not result:
            raise ValueError("Empty response from Gemini AI")

        formatted_result = format_ai_response(result)

        return render_template(
            "disease_detection.html",
            prediction="Image Analysis Completed",
            recommendation=formatted_result
        )

    except Exception as e:

        print("Gemini Disease Detection Error:", repr(e))

        flash(
            "AI image analysis failed. Please check the terminal error and try again.",
            "danger"
        )

        return render_template("disease_detection.html")
