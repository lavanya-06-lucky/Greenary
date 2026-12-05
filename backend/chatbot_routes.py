
import os
from flask import Blueprint, render_template, request, jsonify
from dotenv import load_dotenv
from google import genai

load_dotenv()

chatbot_bp = Blueprint("chatbot", __name__, url_prefix="/chatbot")

api_key = os.getenv("GEMINI_API_KEY")

client = genai.Client(api_key=api_key) if api_key else None


@chatbot_bp.route("/", methods=["GET"])
def chatbot_page():
    return render_template("plant_chatbot.html")


@chatbot_bp.route("/ask", methods=["POST"])
def ask_chatbot():

    message = request.form.get("message", "").strip()
    language = request.form.get("language", "mixed")

    if not message:
        return jsonify({
            "success": False,
            "reply": "Please enter your question."
        }), 400

    if not client:
        return jsonify({
            "success": False,
            "reply": "API key not found. Please check your .env file."
        }), 500

    prompt = f"""
    You are Greenary AI Assistant, a helpful gardening expert.

    Answer questions about:
    - Indoor and outdoor plants
    - Plant diseases and treatments
    - Gardening tips
    - Soil and fertilizers
    - Watering and sunlight
    - Plant care and propagation

    Reply in the user's preferred language: {language}.
    Understand English, Telugu, and Tenglish.
    Keep answers simple, friendly, and practical.
    If the question is unrelated to gardening, politely guide
    the user back to gardening topics.

    User question: {message}
    """

    try:
        response = client.models.generate_content(
            model="gemini-3.5-flash-lite",
            contents=prompt
        )

        return jsonify({
            "success": True,
            "reply": response.text
        })

    except Exception as e:
        print("Gemini Error:", e)

        return jsonify({
            "success": False,
            "reply": "Sorry! AI Assistant is temporarily unavailable. Please try again."
        }), 500
