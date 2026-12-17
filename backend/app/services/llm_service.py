import logging
from typing import List, Optional

from langchain_core.pydantic_v1 import BaseModel as LCBaseModel, Field as LCField
from langchain_groq import ChatGroq

from app.core.config import settings

logger = logging.getLogger(__name__)


class _JDAnalysis(LCBaseModel):
    required_skills: List[str] = LCField(default_factory=list, description="Skills explicitly required for the role")
    preferred_skills: List[str] = LCField(default_factory=list, description="Nice-to-have skills")
    experience_level: Optional[str] = LCField(default=None, description="e.g. Entry, Mid, Senior, Lead")
    minimum_experience: Optional[int] = LCField(default=None, ge=0, description="Minimum years of experience")
    maximum_experience: Optional[int] = LCField(default=None, ge=0, description="Maximum years of experience")
    key_responsibilities: List[str] = LCField(default_factory=list, description="Key job responsibilities")
    qualifications: List[str] = LCField(default_factory=list, description="Required qualifications")


class LLMService:
    """Groq-backed LLM service for job description analysis."""

    def __init__(self) -> None:
        self._llm: Optional[ChatGroq] = None

    @property
    def llm(self) -> ChatGroq:
        if self._llm is None:
            self._llm = ChatGroq(
                groq_api_key=settings.GROQ_API_KEY,
                model_name="llama-3.1-8b-instant",
                temperature=0,
            )
        return self._llm

    def analyze_job_description(self, description: str) -> dict:
        """
        Analyze a job description and extract structured requirements.
        Never uses protected personal characteristics (gender, age, race, religion, etc.).
        """
        structured_llm = self.llm.with_structured_output(_JDAnalysis)
        prompt = (
            "You are an expert recruitment analyst. Extract structured hiring requirements "
            "from the following job description.\n"
            "Rules:\n"
            "- Extract only job-relevant skills, experience, and qualifications.\n"
            "- Do NOT infer or use protected personal characteristics (gender, age, race, "
            "ethnicity, religion, disability, marital status, etc.) for scoring.\n"
            "- Return empty lists when information is not present.\n\n"
            f"Job description:\n{description}\n"
        )
        try:
            result: _JDAnalysis = structured_llm.invoke(prompt)
        except Exception as exc:  # noqa: BLE001
            logger.warning("Groq JD analysis failed: %s", exc)
            return {
                "required_skills": [],
                "preferred_skills": [],
                "experience_level": None,
                "minimum_experience": None,
                "maximum_experience": None,
                "key_responsibilities": [],
                "qualifications": [],
            }
        return {
            "required_skills": result.required_skills or [],
            "preferred_skills": result.preferred_skills or [],
            "experience_level": result.experience_level,
            "minimum_experience": result.minimum_experience,
            "maximum_experience": result.maximum_experience,
            "key_responsibilities": result.key_responsibilities or [],
            "qualifications": result.qualifications or [],
        }


llm_service = LLMService()
