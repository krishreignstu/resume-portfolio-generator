import os
import json

from flask import Flask, render_template, request, render_template_string
from google import genai
from dotenv import load_dotenv


load_dotenv()

app = Flask(__name__)

# Gemini API
api_key = os.getenv("GEMINI_API_KEY")

if not api_key:
    raise ValueError("GEMINI_API_KEY not found in .env file")

client = genai.Client(api_key=api_key)


@app.route("/")
def home():
    return render_template("index.html")


@app.route("/generate", methods=["POST"])
def generate():

    # Get information entered by the user
    resume = request.form.get("resume_text", "").strip()

    if not resume:
        return "Please enter your resume information.", 400

    # Ask Gemini to convert information into structured JSON
    prompt = f"""
Convert the following resume information into JSON.

Return ONLY valid JSON.
Do not use markdown or ```.

Use exactly this structure:

{{
    "name": "",
    "about": "",
    "education": [],
    "skills": [],
    "projects": [],
    "experience": [],
    "contact": {{
        "email": "",
        "github": "",
        "linkedin": ""
    }}
}}

Resume information:
{resume}
"""

    # Generate structured data using Gemini
    response = client.models.generate_content(
        model="gemini-3.7-flash",
        contents=prompt
    )

    # Convert Gemini response into Python dictionary
    resume_data = json.loads(response.text)

    # Create skills HTML
    skills_html = ""

    for skill in resume_data["skills"]:
        skills_html += f'<span class="skill">{skill}</span>'

    # Create education HTML
    education_html = ""

    for education in resume_data["education"]:

        if isinstance(education, dict):

            education_html += f"""
            <div class="education-item">
                <h3>{education.get("degree", "")}</h3>
                <p>{education.get("university", "")}</p>
                <p>{education.get("year", "")}</p>
            </div>
            """

        else:
            education_html += f"<p>{education}</p>"

    # Create projects HTML
    projects_html = ""

    for project in resume_data["projects"]:

        if isinstance(project, dict):

            projects_html += f"""
            <div class="project">
                <h3>{project.get("title", "")}</h3>
                <p>{project.get("description", "")}</p>
                <p>
                    <strong>Technologies:</strong>
                    {project.get("technologies", "")}
                </p>
            </div>
            """

        else:
            projects_html += f"<p>{project}</p>"

    # Create experience HTML
    experience_html = ""

    for experience in resume_data["experience"]:
        experience_html += f"<p>{experience}</p>"

    # Load HTML template
    with open(
         "template.html",
        "r",
        encoding="utf-8"
    ) as file:

        template = file.read()

    # Replace placeholders
    html = html.replace(
        "{{NAME}}",
        resume_data.get("name", "")
    )

    html = html.replace(
        "{{ABOUT}}",
        resume_data.get("about", "")
    )

    html = html.replace(
        "{{SKILLS}}",
        skills_html
    )

    html = html.replace(
        "{{EDUCATION}}",
        education_html
    )

    html = html.replace(
        "{{PROJECTS}}",
        projects_html
    )

    html = html.replace(
        "{{EXPERIENCE}}",
        experience_html
    )

    html = html.replace(
        "{{EMAIL}}",
        resume_data["contact"].get("email", "")
    )

    html = html.replace(
        "{{GITHUB}}",
        resume_data["contact"].get("github", "")
    )

    html = html.replace(
        "{{LINKEDIN}}",
        resume_data["contact"].get("linkedin", "")
    )

    # Make CSS work through Flask
    html = html.replace(
        'href="style.css"',
        'href="/static/style.css"'
    )

    # Display generated resume in browser
    return render_template_string(html)


if __name__ == "__main__":
    app.run(debug=True)