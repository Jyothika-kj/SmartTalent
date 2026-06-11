import csv
import os
from datetime import datetime


EXPORT_DIR = "app/static/exports"


def ensure_export_dir():
    os.makedirs(EXPORT_DIR, exist_ok=True)


def clean_csv_value(value):
    if value is None:
        return ""

    return str(value).replace("\n", " ").replace("\r", " ").strip()


def export_ranking_results_to_csv(job, ranked_candidates, export_type="ranking"):
    ensure_export_dir()

    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    safe_job_title = job.title.replace(" ", "_").replace("/", "_").lower()

    filename = f"{safe_job_title}_{export_type}_{timestamp}.csv"
    file_path = os.path.join(EXPORT_DIR, filename)

    headers = [
        "Rank",
        "Candidate Name",
        "Email",
        "Phone",
        "Experience Years",
        "Domain",
        "Top Skills",
        "Compatibility Score",
        "Skill Score",
        "Experience Score",
        "Project Score",
        "Education Score",
        "Resume Quality Score",
        "Matched Skills",
        "Missing Skills",
        "AI Justification",
        "Status",
    ]

    with open(file_path, mode="w", newline="", encoding="utf-8") as csv_file:
        writer = csv.writer(csv_file)
        writer.writerow(headers)

        for index, item in enumerate(ranked_candidates, start=1):
            candidate = item["candidate"]
            ranking = item["ranking"]
            skills = item.get("skills", [])

            writer.writerow([
                index,
                clean_csv_value(candidate.name),
                clean_csv_value(candidate.email),
                clean_csv_value(candidate.phone),
                clean_csv_value(candidate.experience_years),
                clean_csv_value(candidate.domain),
                clean_csv_value(", ".join(skills)),
                clean_csv_value(ranking.compatibility_score),
                clean_csv_value(ranking.skill_score),
                clean_csv_value(ranking.experience_score),
                clean_csv_value(ranking.project_score),
                clean_csv_value(ranking.education_score),
                clean_csv_value(ranking.resume_quality_score),
                clean_csv_value(ranking.matched_skills),
                clean_csv_value(ranking.missing_skills),
                clean_csv_value(ranking.ai_justification),
                clean_csv_value(ranking.status),
            ])

    return file_path, filename