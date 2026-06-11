from typing import List, Optional

from groq import Groq

from app.config import settings


def generate_rule_based_fit_summary(
    candidate_name: str,
    job_title: str,
    compatibility_score: float,
    matched_skills,
    missing_skills,
    experience_score: float
) -> str:
    matched_skills = matched_skills or []
    missing_skills = missing_skills or []

    matched_text = ", ".join(matched_skills[:5]) if matched_skills else "relevant technical skills"
    missing_text = ", ".join(missing_skills[:3]) if missing_skills else "no major required skills"

    if compatibility_score >= 85:
        strength = "an excellent match"
    elif compatibility_score >= 70:
        strength = "a strong match"
    elif compatibility_score >= 55:
        strength = "a moderate match"
    else:
        strength = "a partial match"

    if experience_score >= 100:
        experience_text = "meets or exceeds the required experience level"
    elif experience_score >= 60:
        experience_text = "partially meets the required experience level"
    else:
        experience_text = "has lower experience compared to the JD requirement"

    summary = (
        f"{candidate_name or 'This candidate'} is {strength} for the {job_title} role "
        f"because they match skills such as {matched_text}. "
        f"The candidate {experience_text}, while missing skills include {missing_text}."
    )

    return summary


def build_ai_summary_prompt(
    candidate_name: str,
    job_title: str,
    compatibility_score: float,
    matched_skills: List[str],
    missing_skills: List[str],
    experience_score: float,
    skill_score: float,
    project_score: float,
    education_score: float
) -> str:
    matched_text = ", ".join(matched_skills[:8]) if matched_skills else "None"
    missing_text = ", ".join(missing_skills[:8]) if missing_skills else "None"

    return f"""
You are an expert HR technical recruiter.

Generate a professional 2-sentence candidate fit summary.

Rules:
- Use simple recruiter-friendly language.
- Mention why the candidate is suitable.
- Mention important matched skills.
- Mention important missing skills only if any.
- Do not exaggerate.
- Do not say the candidate is selected.
- Keep it within 2 sentences.

Candidate Name: {candidate_name or "Candidate"}
Job Role: {job_title}
Compatibility Score: {compatibility_score}%
Skill Score: {skill_score}%
Experience Score: {experience_score}%
Project Relevance Score: {project_score}%
Education Score: {education_score}%
Matched Skills: {matched_text}
Missing Skills: {missing_text}
"""


def generate_groq_fit_summary(
    candidate_name: str,
    job_title: str,
    compatibility_score: float,
    matched_skills: List[str],
    missing_skills: List[str],
    experience_score: float,
    skill_score: float,
    project_score: float,
    education_score: float
) -> Optional[str]:
    if not settings.GROQ_API_KEY:
        return None

    try:
        client = Groq(api_key=settings.GROQ_API_KEY)

        prompt = build_ai_summary_prompt(
            candidate_name=candidate_name,
            job_title=job_title,
            compatibility_score=compatibility_score,
            matched_skills=matched_skills,
            missing_skills=missing_skills,
            experience_score=experience_score,
            skill_score=skill_score,
            project_score=project_score,
            education_score=education_score
        )

        response = client.chat.completions.create(
            model=settings.GROQ_MODEL,
            messages=[
                {
                    "role": "system",
                    "content": "You generate concise HR candidate-fit summaries for technical recruitment."
                },
                {
                    "role": "user",
                    "content": prompt
                }
            ],
            temperature=0.2,
            max_tokens=120
        )

        summary = response.choices[0].message.content.strip()

        if not summary:
            return None

        return summary

    except Exception as e:
        print(f"Groq summary generation failed: {e}")
        return None


def generate_candidate_fit_summary(
    candidate_name: str,
    job_title: str,
    compatibility_score: float,
    matched_skills,
    missing_skills,
    experience_score: float,
    skill_score: float,
    project_score: float,
    education_score: float
) -> str:
    matched_skills = matched_skills or []
    missing_skills = missing_skills or []

    groq_summary = generate_groq_fit_summary(
        candidate_name=candidate_name,
        job_title=job_title,
        compatibility_score=compatibility_score,
        matched_skills=matched_skills,
        missing_skills=missing_skills,
        experience_score=experience_score,
        skill_score=skill_score,
        project_score=project_score,
        education_score=education_score
    )

    if groq_summary:
        return groq_summary

    return generate_rule_based_fit_summary(
        candidate_name=candidate_name,
        job_title=job_title,
        compatibility_score=compatibility_score,
        matched_skills=matched_skills,
        missing_skills=missing_skills,
        experience_score=experience_score
    )