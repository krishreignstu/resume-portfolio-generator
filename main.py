import os
import json
from dotenv import load_dotenv
from google import genai

load_dotenv()

api_key = os.getenv("GEMINI_API_KEY")
client = genai.Client(api_key=api_key)

# Read resume
with open("resume.txt", "r", encoding="utf-8") as file:
    resume = file.read()

# Ask Gemini to convert resume into structured JSON
prompt = f"""
Convert the following resume into JSON.

Return ONLY valid JSON. Do not use markdown or ```.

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

Resume:
{resume}
"""

response = client.models.generate_content(
    model="gemini-3.6-flash",
    contents=prompt
)

resume_data = json.loads(response.text)

# Read HTML template
with open("template.html", "r", encoding="utf-8") as file:
    template = file.read()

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
            <p><strong>Technologies:</strong> {project.get("technologies", "")}</p>
        </div>
        """
    else:
        projects_html += f"<p>{project}</p>"

# Create experience HTML
experience_html = ""

for experience in resume_data["experience"]:
    experience_html += f"<p>{experience}</p>"

# Replace placeholders
html = template.replace("{{NAME}}", resume_data["name"])
html = html.replace("{{ABOUT}}", resume_data["about"])
html = html.replace("{{SKILLS}}", skills_html)
html = html.replace("{{EDUCATION}}", education_html)
html = html.replace("{{PROJECTS}}", projects_html)
html = html.replace("{{EXPERIENCE}}", experience_html)

html = html.replace(
    "{{EMAIL}}",
    resume_data["contact"]["email"]
)

html = html.replace(
    "{{GITHUB}}",
    resume_data["contact"]["github"]
)

html = html.replace(
    "{{LINKEDIN}}",
    resume_data["contact"]["linkedin"]
)

# Generate final portfolio
with open("portfolio.html", "w", encoding="utf-8") as file:
    file.write(html)

print("Portfolio generated successfully!")
print("Open portfolio.html in your browser.")