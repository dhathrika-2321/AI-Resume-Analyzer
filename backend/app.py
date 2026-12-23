
import os
import json
import time
from io import BytesIO

from flask import Flask, request, jsonify
from flask_cors import CORS
from PyPDF2 import PdfReader
from dotenv import load_dotenv
from google import genai

# Load environment variables
load_dotenv()

app = Flask(__name__)
CORS(app)

# Connect to Gemini
api_key = os.getenv("GEMINI_API_KEY")
client = genai.Client(api_key=api_key) if api_key else None

# Try these models in order
GEMINI_MODELS = [
    "gemini-3.8-flash",
    "gemini-3.5-flash-lite"
]


@app.route("/", methods=["GET"])
def home():
    return jsonify({
        "message": "ResumeAI backend is running!"
    })


def extract_pdf_text(file):
    """Extract readable text from an uploaded PDF."""

    pdf = PdfReader(BytesIO(file.read()))
    resume_text = ""

    for page in pdf.pages:
        resume_text += page.extract_text() or ""

    if not resume_text.strip():
        raise ValueError("No readable text found in this PDF.")

    return resume_text


@app.route("/api/extract-resume", methods=["POST"])
def extract_resume():

    if "resume" not in request.files:
        return jsonify({"error": "Please upload a resume PDF."}), 400

    file = request.files["resume"]

    if not file.filename or not file.filename.lower().endswith(".pdf"):
        return jsonify({"error": "Please upload a PDF file."}), 400

    try:
        resume_text = extract_pdf_text(file)

        return jsonify({
            "message": "Resume extracted successfully!",
            "resume_text": resume_text
        })

    except Exception as error:
        return jsonify({"error": str(error)}), 400


@app.route("/api/analyze-resume", methods=["POST"])
def analyze_resume():

    if "resume" not in request.files:
        return jsonify({"error": "Please upload a resume PDF."}), 400

    file = request.files["resume"]
    job_description = request.form.get(
        "job_description", ""
    ).strip()

    if not file.filename or not file.filename.lower().endswith(".pdf"):
        return jsonify({"error": "Please upload a PDF file."}), 400

    if not job_description:
        return jsonify({"error": "Please enter a job description."}), 400

    if not client:
        return jsonify({
            "error": "Gemini API key is missing. Check backend/.env."
        }), 500

    try:
        # Extract resume text
        resume_text = extract_pdf_text(file)

        # Prepare AI prompt
        prompt = f"""
You are an expert resume analyzer and career assistant.

Compare the candidate's resume with the job description.

RESUME:
{resume_text[:15000]}

JOB DESCRIPTION:
{job_description[:8000]}

Analyze the information honestly. Do not invent skills,
qualifications, or experience.

Return ONLY valid JSON using this exact structure:

{{
    "match_score": 75,
    "matching_skills": ["Python", "SQL"],
    "missing_skills": ["Power BI", "AWS"],
    "suggestions": [
        "Add measurable achievements to your projects.",
        "Highlight relevant technical skills."
    ],
    "summary": "A short explanation of how well the resume matches the job."
}}

Rules:
- match_score must be a number between 0 and 100.
- matching_skills must contain skills supported by the resume.
- missing_skills must contain relevant job requirements not clearly shown in the resume.
- suggestions must be practical and specific.
- Return JSON only, without Markdown.
"""

        # Try Gemini models with retries
        last_error = None
        result = None

        for model_name in GEMINI_MODELS:
            print(f"Trying Gemini model: {model_name}")

            for attempt in range(2):
                try:
                    response = client.models.generate_content(
                        model=model_name,
                        contents=prompt,
                        config={
                            "response_mime_type": "application/json"
                        }
                    )

                    if not response.text:
                        raise ValueError("Gemini returned an empty response.")

                    result = json.loads(response.text)
                    print(f"Success using {model_name}")
                    break

                except Exception as error:
                    last_error = error
                    error_message = str(error).lower()

                    print(
                        f"{model_name}, attempt {attempt + 1} failed: {error}"
                    )

                    # Retry temporary service errors once
                    temporary_error = any(
                        term in error_message
                        for term in [
                            "503",
                            "unavailable",
                            "high demand",
                            "429",
                            "resource_exhausted",
                            "500",
                            "internal"
                        ]
                    )

                    if temporary_error and attempt == 0:
                        time.sleep(3)
                        continue

                    # Try the next model
                    break

            if result is not None:
                break

        if result is None:
            print(f"All Gemini models failed: {last_error}")

            return jsonify({
                "error": (
                    "Gemini AI is temporarily unavailable or the "
                    "models could not process your request. "
                    "Please try again later."
                )
            }), 503

        # Validate the AI response
        score = result.get("match_score")

        if (
            isinstance(score, bool)
            or not isinstance(score, (int, float))
            or not 0 <= score <= 100
        ):
            return jsonify({
                "error": "Gemini returned an invalid match score. Please try again."
            }), 500

        return jsonify({
            "message": "AI resume analysis completed successfully!",
            "analysis": result
        })

    except json.JSONDecodeError:
        return jsonify({
            "error": "Gemini returned invalid JSON. Please try again."
        }), 500

    except ValueError as error:
        return jsonify({"error": str(error)}), 400

    except Exception as error:
        print(f"Backend error: {error}")

        return jsonify({
            "error": "Something went wrong while analyzing your resume."
        }), 500


if __name__ == "__main__":
    app.run(debug=True, port=5000)
