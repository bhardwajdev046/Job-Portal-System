import json
from django.conf import settings
from openai import OpenAI


def get_ai_match_score(
    job_description, required_skills="", candidate_skills=""
):
    api_key = getattr(settings, "OPENAI_API_KEY", None)

    # Key check
    if not api_key or api_key == "YOUR_OPENAI_API_KEY_HERE":
        return None

    try:
        # Groq API Client (Free & Super Fast)
        client = OpenAI(
            api_key=api_key, base_url="https://api.groq.com/openai/v1"
        )

        prompt = f"""
        Compare the Candidate Skills with Job Requirements.

        --- JOB DESCRIPTION ---
        {job_description}

        --- JOB REQUIRED SKILLS ---
        {required_skills}

        --- CANDIDATE SKILLS ---
        {candidate_skills}

        Task:
        1. Calculate match score between 0 to 100 based on overlap between Candidate Skills and Job Skills/Description.
        2. Identify 1 to 3 key missing skills that candidate needs for this job.
        3. Write a 1-line reason summary.

        Return strictly valid JSON only:
        {{
            "match_score": 85,
            "missing_skills": ["Docker", "AWS"],
            "summary": "Candidate has basic scripting knowledge but lacks DevOps containerization tools."
        }}
        """

        response = client.chat.completions.create(
            model="llama-3.3-70b-versatile",
            messages=[{"role": "user", "content": prompt}],
            response_format={"type": "json_object"},
            temperature=0.2,
        )

        return json.loads(response.choices[0].message.content)

    except Exception as e:
        print("🔴 REAL AI ERROR IN TERMINAL:", e)
        # Fallback response to prevent site crash
        return {
            "match_score": 50,
            "missing_skills": ["API Configuration Pending"],
            "summary": "Unable to calculate AI score right now.",
        }