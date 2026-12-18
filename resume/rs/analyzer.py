import os
import pdfplumber
import spacy
import json
from groq import Groq

def extract_text_from_pdf(pdf_path):
    text = ""

    try:
        with pdfplumber.open(pdf_path) as pdf:
            for page in pdf.pages:
                page_text = page.extract_text()
                if page_text:
                    text += page_text + "\n"

        return text.strip()

    except Exception as e:
        print("PDF ERROR:", e)
        return None


def analyze_resume_llm(resume_text: str, job_dp: str) -> dict:
    prompt = f"""
    You are an AI resume analyzer. Given a resume and job description, return ONLY valid JSON.

    Extract:
    1. All skills mentioned in the resume
    2. Total years of experience
    3. Project categories (e.g. AI, Web Development, Data Science)
    4. Resume relevance score (0-100) based on the job description
    5. One best job title for this resume (2-4 words, e.g. Python Developer)

    Resume:
    {resume_text}

    Job Description:
    {job_dp}

    Return ONLY this JSON structure, no extra text:
    {{
        "rank": "<score out of 100>",
        "skills": ["skill1", "skill2"],
        "total_experience": "<years>",
        "project_categories": ["category1", "category2"],
        "recommended_job_title": "<job title>"
    }}
    """
    api_key = os.environ.get('GROQ_API_KEY')
    if not api_key:
        return {"error": "GROQ_API_KEY environment variable is not configured."}

    try:
        client = Groq(api_key=api_key, timeout=30.0, max_retries=1)
        response = client.chat.completions.create(
            model="openai/gpt-oss-120b",
            messages=[{'role': 'user', 'content': prompt}],
            temperature=0.3,  # Lower = more consistent JSON output
            response_format={'type': "json_object"}
        )
        result = response.choices[0].message.content
        result = result.strip().strip("```json").strip("```").strip()
        return json.loads(result)
    except json.JSONDecodeError as e:
        return {"error": f"JSON parse failed: {str(e)}", "raw": result}
    except Exception as e:
        return {"error": str(e)}

def process_resume(pdf_path, job_dp):

    resume_text = extract_text_from_pdf(pdf_path)

    if not resume_text:
        return {"error": "No text extracted from PDF"}

    resume_text = resume_text[:4000]

    print("TEXT LENGTH:", len(resume_text))

    result = analyze_resume_llm(resume_text, job_dp)

    return result
