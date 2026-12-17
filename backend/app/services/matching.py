import logging
from typing import Any, Dict, List, Optional, Tuple
from uuid import UUID

from langgraph.graph import END, StateGraph
from typing_extensions import TypedDict

from app.models.job_analysis import JobAnalysis
from app.models.match_result import MatchResult
from app.repositories.candidate import CandidateRepository
from app.repositories.job import JobRepository
from app.repositories.matching import (
    JobAnalysisRepository,
    MatchResultRepository,
)
from app.services.llm_service import llm_service

logger = logging.getLogger(__name__)

# Scoring weights (explainable; safeguards: no protected characteristics)
SKILLS_WEIGHT = 0.5
EXPERIENCE_WEIGHT = 0.3
EDUCATION_WEIGHT = 0.2


class _CandidateProfile(TypedDict):
    id: UUID
    skills: List[str]
    education: List[dict]
    total_experience: Optional[int]


class _MatchingState(TypedDict, total=False):
    job_analysis: Dict[str, Any]
    candidates: List[_CandidateProfile]
    index: int
    results: List[Dict[str, Any]]


class MatchingService:
    """Orchestrates JD analysis and candidate-job matching via LangGraph."""

    # ------------------------------------------------------------------
    # Pure, explainable scoring (unit-testable, no protected characteristics)
    # ------------------------------------------------------------------
    @staticmethod
    def _normalize_skill(skill: str) -> str:
        return skill.strip().lower()

    @classmethod
    def compute_skills_score(
        cls,
        candidate_skills: List[str],
        job_required_skills: List[str],
        job_preferred_skills: List[str],
    ) -> Tuple[float, List[str], List[str]]:
        """Return (score 0-100, matched_skills, missing_skills)."""
        cand_set = {cls._normalize_skill(s) for s in candidate_skills if s}
        req_set = {cls._normalize_skill(s) for s in job_required_skills if s}
        pref_set = {cls._normalize_skill(s) for s in job_preferred_skills if s}

        matched = sorted(req_set & cand_set)
        missing = sorted(req_set - cand_set)

        if not req_set:
            return 50.0, matched, missing

        base = (len(matched) / len(req_set)) * 100.0
        pref_matched = len(pref_set & cand_set)
        bonus = min(pref_matched * 5.0, 20.0)
        score = min(base + bonus, 100.0)
        return round(score, 2), matched, missing

    @classmethod
    def compute_experience_score(
        cls,
        candidate_years: Optional[int],
        min_experience: Optional[int],
        max_experience: Optional[int],
    ) -> float:
        """Return score 0-100 based on experience fit within range."""
        if candidate_years is None:
            return 50.0
        if min_experience is None and max_experience is None:
            return 75.0
        if min_experience is not None and candidate_years < min_experience:
            gap = min_experience - candidate_years
            return round(max(20.0, 100.0 - (gap * 15.0)), 2)
        if max_experience is not None and candidate_years > max_experience:
            gap = candidate_years - max_experience
            return round(max(60.0, 100.0 - (gap * 5.0)), 2)
        return 100.0

    @classmethod
    def compute_education_score(
        cls,
        candidate_education: List[dict],
        job_qualifications: List[str],
    ) -> float:
        """Return score 0-100 based on education vs job qualifications."""
        if not job_qualifications:
            return 75.0 if candidate_education else 50.0
        edu_text = " ".join(str(e) for e in candidate_education).lower()
        if not edu_text.strip():
            return 40.0
        qual_matched = sum(1 for q in job_qualifications if q.lower() in edu_text)
        if qual_matched == 0:
            return 60.0
        return round(min(100.0, 60.0 + (qual_matched * 20.0)), 2)

    @classmethod
    def explain_score(
        cls,
        skills_score: float,
        experience_score: float,
        education_score: float,
        matched_skills: List[str],
        missing_skills: List[str],
    ) -> str:
        parts: List[str] = []
        parts.append(f"Overall match is a weighted blend: skills {SKILLS_WEIGHT:.0%}, "
                     f"experience {EXPERIENCE_WEIGHT:.0%}, education {EDUCATION_WEIGHT:.0%}.")
        if matched_skills:
            parts.append(f"Matched required skills: {', '.join(matched_skills)}.")
        if missing_skills:
            parts.append(f"Missing required skills: {', '.join(missing_skills)}.")
        parts.append(f"Skills fit: {skills_score:.0f}/100, experience fit: "
                     f"{experience_score:.0f}/100, education fit: {education_score:.0f}/100.")
        parts.append("Scoring uses only job-relevant criteria; no protected personal "
                     "characteristics are considered.")
        return " ".join(parts)

    # ------------------------------------------------------------------
    # LangGraph orchestration
    # ------------------------------------------------------------------
    def _build_graph(self) -> StateGraph:
        workflow = StateGraph(_MatchingState)

        def match_one_node(state: _MatchingState) -> _MatchingState:
            job_analysis = state.get("job_analysis") or {}
            candidates = state.get("candidates") or []
            idx = state.get("index", 0)
            results = list(state.get("results", []))

            if idx >= len(candidates):
                return state

            profile = candidates[idx]
            required_skills = job_analysis.get("required_skills", [])
            preferred_skills = job_analysis.get("preferred_skills", [])
            min_exp = job_analysis.get("minimum_experience")
            max_exp = job_analysis.get("maximum_experience")
            qualifications = job_analysis.get("qualifications", [])

            skills_score, matched_skills, missing_skills = self.compute_skills_score(
                profile["skills"], required_skills, preferred_skills
            )
            experience_score = self.compute_experience_score(
                profile.get("total_experience"), min_exp, max_exp
            )
            education_score = self.compute_education_score(
                profile.get("education", []), qualifications
            )
            overall = round(
                skills_score * SKILLS_WEIGHT
                + experience_score * EXPERIENCE_WEIGHT
                + education_score * EDUCATION_WEIGHT,
                2,
            )
            explanation = self.explain_score(
                skills_score, experience_score, education_score,
                matched_skills, missing_skills,
            )

            results.append({
                "candidate_id": profile["id"],
                "overall_score": overall,
                "skills_score": skills_score,
                "experience_score": experience_score,
                "education_score": education_score,
                "explanation": explanation,
                "matched_skills": matched_skills,
                "missing_skills": missing_skills,
                "candidate_skills": profile["skills"],
                "job_required_skills": required_skills,
            })
            state["index"] = idx + 1
            state["results"] = results
            return state

        def should_continue(state: _MatchingState) -> str:
            idx = state.get("index", 0)
            candidates = state.get("candidates") or []
            return "match" if idx < len(candidates) else END

        workflow.add_node("match", match_one_node)
        workflow.add_conditional_edges("match", should_continue)
        workflow.set_entry_point("match")
        return workflow.compile()

    # ------------------------------------------------------------------
    # Service entry points (session-aware)
    # ------------------------------------------------------------------
    def analyze_job(self, db, job_id: UUID) -> JobAnalysis:
        """Analyze a job description and persist the JobAnalysis."""
        job_repo = JobRepository(db)
        job = job_repo.get(str(job_id))
        if not job:
            raise ValueError(f"Job {job_id} not found")

        analysis_data = llm_service.analyze_job_description(job.description)

        analysis = {
            "analysis_version": "1.0",
            "raw_description": job.description,
            "extracted_required_skills": analysis_data.get("required_skills", []),
            "extracted_preferred_skills": analysis_data.get("preferred_skills", []),
            "extracted_experience_level": analysis_data.get("experience_level"),
            "extracted_minimum_experience": analysis_data.get("minimum_experience"),
            "extracted_maximum_experience": analysis_data.get("maximum_experience"),
            "extracted_key_responsibilities": analysis_data.get("key_responsibilities", []),
            "extracted_qualifications": analysis_data.get("qualifications", []),
        }
        repo = JobAnalysisRepository(db)
        return repo.create_or_update(job_id, analysis)

    def match_candidates_to_job(
        self,
        db,
        job_id: UUID,
        candidate_ids: Optional[List[UUID]] = None,
        limit: int = 50,
    ) -> List[MatchResult]:
        """Match candidates to a job, persist results, return ranked matches."""
        job_repo = JobRepository(db)
        job = job_repo.get(str(job_id))
        if not job:
            raise ValueError(f"Job {job_id} not found")

        analysis_repo = JobAnalysisRepository(db)
        analysis = analysis_repo.get_by_job(job_id)
        if analysis is None:
            analysis = self.analyze_job(db, job_id)

        job_analysis = {
            "required_skills": analysis.extracted_required_skills or [],
            "preferred_skills": analysis.extracted_preferred_skills or [],
            "minimum_experience": analysis.extracted_minimum_experience,
            "maximum_experience": analysis.extracted_maximum_experience,
            "qualifications": analysis.extracted_qualifications or [],
        }

        # Resolve candidates to match
        cand_repo = CandidateRepository(db)
        if candidate_ids:
            profiles: List[_CandidateProfile] = []
            for cid in candidate_ids:
                cand = cand_repo.get(str(cid))
                if cand:
                    profiles.append({
                        "id": cand.id,
                        "skills": cand.skills or [],
                        "education": cand.education or [],
                        "total_experience": cand.total_experience,
                    })
        else:
            all_candidates = cand_repo.get_multi()
            profiles = [{
                "id": c.id,
                "skills": c.skills or [],
                "education": c.education or [],
                "total_experience": c.total_experience,
            } for c in all_candidates]

        if not profiles:
            return []

        # Run LangGraph orchestration over candidates
        graph = self._build_graph()
        initial_state: _MatchingState = {
            "job_analysis": job_analysis,
            "candidates": profiles,
            "index": 0,
            "results": [],
        }
        final_state = graph.invoke(initial_state)  # type: ignore[arg-type]

        # Persist results
        match_repo = MatchResultRepository(db)
        results: List[MatchResult] = []
        for item in final_state.get("results", []):
            match = match_repo.create_or_update(
                job_id,
                item["candidate_id"],
                {
                    "overall_score": item["overall_score"],
                    "skills_score": item["skills_score"],
                    "experience_score": item["experience_score"],
                    "education_score": item["education_score"],
                    "explanation": item["explanation"],
                    "matched_skills": item["matched_skills"],
                    "missing_skills": item["missing_skills"],
                    "candidate_skills": item["candidate_skills"],
                    "job_required_skills": item["job_required_skills"],
                },
            )
            results.append(match)

        results.sort(key=lambda m: m.overall_score, reverse=True)
        return results[:limit]
