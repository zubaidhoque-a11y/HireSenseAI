import re
from typing import List, Optional

from app.schemas.resume import ExtractedCandidateInfo


# Common skill keywords for detection
COMMON_SKILLS = [
    "python", "java", "javascript", "typescript", "c++", "c#", "c",
    "ruby", "php", "swift", "kotlin", "go", "rust", "scala",
    "react", "angular", "vue", "django", "flask", "fastapi",
    "spring", "express", "node.js", "nodejs",
    "sql", "postgresql", "mysql", "mongodb", "redis", "elasticsearch",
    "aws", "azure", "gcp", "docker", "kubernetes", "terraform",
    "git", "jenkins", "ci/cd", "agile", "scrum",
    "machine learning", "deep learning", "ai", "nlp", "computer vision",
    "pandas", "numpy", "tensorflow", "pytorch", "scikit-learn",
    "html", "css", "sass", "less", "bootstrap", "tailwind",
    "rest", "graphql", "api", "microservices",
    "linux", "unix", "windows", "macos",
    "jira", "confluence", "slack", "trello",
    "figma", "sketch", "adobe", "photoshop", "illustrator",
    "tableau", "power bi", "excel", "spss", "sas",
    "project management", "product management", "business analysis",
    "communication", "leadership", "teamwork", "problem solving",
]

# Degree keywords for education detection
DEGREE_KEYWORDS = [
    "bachelor", "master", "phd", "doctorate", "associate",
    "bs", "ba", "bsc", "msc", "ma", "mba", "meng",
    "diploma", "certificate", "high school", "ged",
]

# Section headers commonly found in resumes
SECTION_HEADERS = [
    "experience", "work experience", "employment", "professional experience",
    "education", "academic background", "qualifications",
    "skills", "technical skills", "core competencies",
    "projects", "certifications", "awards", "publications",
]


def extract_email(text: str) -> Optional[str]:
    """Extract the first email address from text."""
    email_pattern = r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b"
    match = re.search(email_pattern, text)
    return match.group(0) if match else None


def extract_phone(text: str) -> Optional[str]:
    """Extract the first phone number from text."""
    phone_patterns = [
        r"\+?\d{1,3}[-.\s]?\(?\d{3}\)?[-.\s]?\d{3}[-.\s]?\d{4}",
        r"\(?\d{3}\)?[-.\s]?\d{3}[-.\s]?\d{4}",
        r"\d{3}[-.\s]\d{3}[-.\s]\d{4}",
    ]
    for pattern in phone_patterns:
        match = re.search(pattern, text)
        if match:
            return match.group(0)
    return None


def extract_full_name(text: str) -> Optional[str]:
    """
    Extract the full name from the beginning of the resume.
    Heuristic: take the first non-empty line that looks like a name
    (2-4 words, no email/phone, not a section header).
    """
    lines = [line.strip() for line in text.split("\n") if line.strip()]
    if not lines:
        return None

    # Skip lines that contain email or phone
    for line in lines[:5]:
        if "@" in line or re.search(r"\d{3}[-.\s]\d{3}", line):
            continue
        # Check if it looks like a section header
        if any(header in line.lower() for header in SECTION_HEADERS):
            continue
        words = line.split()
        if 2 <= len(words) <= 4:
            return line

    return None


def extract_skills(text: str) -> List[str]:
    """
    Extract skills from text by looking for a skills section
    and matching against known skill keywords.
    """
    text_lower = text.lower()
    found_skills = set()

    # Try to find a skills section
    skills_section = ""
    lines = text.split("\n")
    in_skills_section = False
    for line in lines:
        line_lower = line.lower().strip()
        if any(h in line_lower for h in ["skills", "technical skills", "core competencies"]):
            in_skills_section = True
            continue
        if in_skills_section:
            # Stop at next known section header
            if any(h in line_lower for h in SECTION_HEADERS if h not in ["skills", "technical skills", "core competencies"]):
                break
            if line.strip():
                skills_section += line + " "

    # Search in skills section first, then full text
    search_text = skills_section if skills_section else text_lower
    for skill in COMMON_SKILLS:
        # Use word boundary matching for skills
        pattern = r"\b" + re.escape(skill) + r"\b"
        if re.search(pattern, search_text):
            found_skills.add(_title_case_skill(skill))

    # Also try comma-separated skills in skills section
    if skills_section:
        for item in re.split(r"[,;•\n]", skills_section):
            item = item.strip()
            if item and len(item) < 50:
                found_skills.add(_title_case_skill(item))

    return sorted(found_skills)


def _title_case_skill(skill: str) -> str:
    """Title-case a skill while preserving known acronyms (e.g. SQL, API)."""
    acronyms = {"sql", "api", "html", "css", "aws", "gcp", "ui", "ux", "ai", "ml", "nlp", "ci/cd"}
    if skill.lower() in acronyms:
        return skill.upper()
    return skill.title()


def extract_education(text: str) -> List[dict]:
    """
    Extract education entries from text.
    Looks for degree keywords and surrounding context.
    """
    education = []
    lines = text.split("\n")

    for i, line in enumerate(lines):
        line_lower = line.lower()
        if any(degree in line_lower for degree in DEGREE_KEYWORDS):
            entry = {"degree": line.strip()}
            # Look for school on next line
            if i + 1 < len(lines):
                next_line = lines[i + 1].strip()
                if next_line and not any(h in next_line.lower() for h in SECTION_HEADERS):
                    entry["school"] = next_line
            # Look for year
            year_match = re.search(r"(19|20)\d{2}", line)
            if year_match:
                entry["year"] = year_match.group(0)
            education.append(entry)

    return education


def extract_experience(text: str) -> List[dict]:
    """
    Extract work experience entries from text.
    Looks for date ranges and company/title patterns.
    """
    experience = []
    lines = text.split("\n")

    # Pattern for date ranges like "2020 - 2023" or "Jan 2020 - Present"
    date_range_pattern = re.compile(
        r"((?:Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)?\s*\d{4})\s*[-–—]\s*"
        r"((?:Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)?\s*\d{4}|Present|Current)"
    )

    for i, line in enumerate(lines):
        if date_range_pattern.search(line):
            entry = {"summary": line.strip()}
            # Look for company/title on previous or next line
            if i > 0:
                prev = lines[i - 1].strip()
                if prev and not date_range_pattern.search(prev):
                    entry["company_or_title"] = prev
            if i + 1 < len(lines):
                nxt = lines[i + 1].strip()
                if nxt and not date_range_pattern.search(nxt):
                    if "company_or_title" not in entry:
                        entry["company_or_title"] = nxt
            experience.append(entry)

    return experience


def extract_years_of_experience(text: str, experience_entries: List[dict]) -> Optional[int]:
    """
    Estimate years of experience from explicit mentions or date ranges.
    Returns None if not reasonably derivable.
    """
    # Look for explicit "X years of experience" mentions
    explicit_patterns = [
        r"(\d+)\s*(?:\+?\s*)?years?\s*of\s*experience",
        r"(\d+)\s*years?\s*experience",
        r"over\s*(\d+)\s*years?",
    ]
    for pattern in explicit_patterns:
        match = re.search(pattern, text, re.IGNORECASE)
        if match:
            years = int(match.group(1))
            if 0 <= years <= 50:
                return years

    # Try to calculate from date ranges in experience entries
    total_years = 0
    for entry in experience_entries:
        summary = entry.get("summary", "")
        date_matches = re.findall(r"(19|20)\d{2}", summary)
        if len(date_matches) >= 2:
            try:
                start = int(date_matches[-2])
                end = int(date_matches[-1])
                years = end - start
                if 0 <= years <= 50:
                    total_years += years
            except ValueError:
                continue

    return total_years if total_years > 0 else None


def extract_candidate_info(text: str) -> ExtractedCandidateInfo:
    """
    Extract candidate information from resume text using deterministic parsing.

    Does not use LLMs. Uses regex and pattern matching only.
    Unknown fields remain null or empty.
    """
    email = extract_email(text)
    phone = extract_phone(text)
    full_name = extract_full_name(text)
    skills = extract_skills(text)
    education = extract_education(text)
    experience = extract_experience(text)
    years_of_experience = extract_years_of_experience(text, experience)

    return ExtractedCandidateInfo(
        full_name=full_name,
        email=email,
        phone=phone,
        skills=skills,
        education=education,
        experience=experience,
        years_of_experience=years_of_experience,
    )
