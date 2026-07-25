from typing import Literal

from pydantic import BaseModel, Field


class PersonalInfo(BaseModel):
    full_name: str
    email: str
    phone: str = ""
    city: str = ""
    linkedin: str = ""


class Experience(BaseModel):
    title: str
    company: str
    start_date: str
    end_date: str = ""
    location: str = ""
    bullets: list[str] = Field(default_factory=list)


class Education(BaseModel):
    degree: str
    school: str
    start_date: str
    end_date: str = ""
    location: str = ""


class LanguageSkill(BaseModel):
    name: str
    level: str = ""


class CVContent(BaseModel):
    """Contenu d'un CV, sans les options de présentation (template, langue du document)."""

    personal_info: PersonalInfo
    summary: str = ""
    experiences: list[Experience] = Field(default_factory=list)
    educations: list[Education] = Field(default_factory=list)
    skills: list[str] = Field(default_factory=list)
    languages: list[LanguageSkill] = Field(default_factory=list)


class CVData(CVContent):
    template: Literal["classique", "moderne"] = "classique"
    cv_language: Literal["fr", "en"] = "fr"
