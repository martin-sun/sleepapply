import json
import os
import sys
import argparse
import logging
from typing import List, Dict, Optional, Any
import pdfplumber
import yaml
from dotenv import load_dotenv
from openai import OpenAI
from pydantic import BaseModel, EmailStr, Field

# Load environment variables
load_dotenv()

# Setup Logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s - %(message)s",
    handlers=[
        logging.StreamHandler(sys.stdout)
    ]
)
logger = logging.getLogger("parser")


class PersonalInfo(BaseModel):
    """Represents the candidate's personal contact and social links."""
    name: str = Field(description="The full name of the candidate")
    title: str = Field(description="Professional title or summary designation")
    email: EmailStr = Field(description="Primary contact email address")
    phone: str = Field(description="Primary contact phone number")
    location: str = Field(description="Geographic location of the candidate")
    github: Optional[str] = Field(None, description="GitHub profile URL")
    linkedin: Optional[str] = Field(None, description="LinkedIn profile URL")


class JobExperience(BaseModel):
    """Represents a specific professional role in the candidate's history."""
    company: str = Field(description="Name of the company or organization")
    role: str = Field(description="Job title or role held")
    period: str = Field(description="Time duration of the role, e.g., 'Jan 2025 — Present'")
    location: Optional[str] = Field(None, description="Location of the role")
    technologies: List[str] = Field(default_factory=list, description="Technologies and frameworks used in this role")
    highlights: List[str] = Field(default_factory=list, description="List of achievements, metrics, and bullet points")


class ProjectDetail(BaseModel):
    """Represents a major side project or product created by the candidate."""
    name: str = Field(description="Name of the project")
    role: str = Field(description="Candidate's role in the project")
    description: str = Field(description="A brief description of what the project does")
    technologies: List[str] = Field(default_factory=list, description="Technologies and frameworks used in the project")
    live_url: Optional[str] = Field(None, description="Active website or live demo URL for the project")


class SkillSet(BaseModel):
    """Categorized technical capabilities of the candidate."""
    backend: List[str] = Field(default_factory=list, description="Backend frameworks, languages, and architecture skills")
    frontend: List[str] = Field(default_factory=list, description="Frontend frameworks, design systems, and mobile skills")
    data_storage: List[str] = Field(default_factory=list, description="Databases, caching layers, and search engines")
    devops_cloud: List[str] = Field(default_factory=list, description="Cloud infrastructure, containerization, and CI/CD tools")
    ai_workflows: List[str] = Field(default_factory=list, description="LLM integration, RAG, prompt engineering, and agent systems")
    integrations: List[str] = Field(default_factory=list, description="Third-party APIs, payments, messaging, and integrations")


class CandidateProfile(BaseModel):
    """The complete structured candidate resume profile."""
    personal_info: PersonalInfo
    summary: str = Field(description="A high-level professional summary of the candidate")
    skills: SkillSet
    experience: List[JobExperience] = Field(default_factory=list)
    projects: List[ProjectDetail] = Field(default_factory=list)
    languages: Dict[str, str] = Field(default_factory=dict, description="Languages spoken and proficiency levels")


def load_settings(config_path: str) -> Dict[str, Any]:
    """
    Loads project configuration from a YAML file.

    Args:
        config_path (str): Path to the settings.yaml configuration file.

    Returns:
        Dict[str, Any]: Parsed configuration dictionary.
    """
    if not os.path.exists(config_path):
        logger.warning(f"Configuration file not found at: {config_path}. Using default settings.")
        return {}
    try:
        with open(config_path, "r", encoding="utf-8") as f:
            return yaml.safe_load(f) or {}
    except Exception as e:
        logger.error(f"Failed to parse settings file: {e}")
        return {}


def extract_text_from_pdf(pdf_path: str) -> str:
    """
    Extracts raw text from a PDF file using pdfplumber.

    Args:
        pdf_path (str): The absolute path to the resume PDF file.

    Returns:
        str: Unstructured text content of the PDF.
    """
    logger.info(f"Extracting text from: {pdf_path}")
    if not os.path.exists(pdf_path):
        raise FileNotFoundError(f"PDF file not found at: {pdf_path}")

    extracted_text = []
    with pdfplumber.open(pdf_path) as pdf:
        total_pages = len(pdf.pages)
        for index, page in enumerate(pdf.pages):
            page_text = page.extract_text()
            if page_text:
                extracted_text.append(page_text)
            logger.info(f"Parsed page {index + 1}/{total_pages}")

    return "\n\n".join(extracted_text)


def parse_resume_with_llm(resume_text: str, llm_config: Dict[str, Any]) -> Dict[str, Any]:
    """
    Calls the OpenAI-compatible Kimi API to parse raw resume text into structured JSON.

    Args:
        resume_text (str): The raw unstructured resume text.
        llm_config (Dict[str, Any]): LLM settings from settings.yaml.

    Returns:
        Dict[str, Any]: Parsed structured resume data matching the schema.
    """
    logger.info("Sending resume text to Kimi API for structured parsing...")
    
    api_key = os.getenv("KIMI_API_KEY")
    base_url = os.getenv("KIMI_BASE_URL", "https://api.kimi.com/coding/")
    model_name = llm_config.get("model") or os.getenv("KIMI_MODEL", "kimi-k2.6")
    temperature = llm_config.get("temperature", 0.1)

    if not api_key:
        raise ValueError("KIMI_API_KEY environment variable is not set in .env file.")

    client = OpenAI(api_key=api_key, base_url=base_url)

    system_prompt = (
        "You are an expert recruitment system and parsing agent. "
        "Your task is to analyze the unstructured text of a candidate's resume and parse it into a structured JSON object "
        "complying with the designated candidate profile schema. "
        "Ensure all details, including dates, project names, metrics, technologies, and bullet points, are fully captured. "
        "Categorize skills accurately into standard domains. "
        "Return ONLY a clean, valid JSON object without markdown syntax or wrappers."
    )

    user_prompt = f"Please parse this raw resume text into the structured schema:\n\n{resume_text}"

    response = client.chat.completions.create(
        model=model_name,
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt}
        ],
        temperature=temperature,
        response_format={"type": "json_object"}
    )

    result_content = response.choices[0].message.content
    if not result_content:
        raise ValueError("Received empty response from Kimi API.")

    return json.loads(result_content)


def main():
    """
    Main entry point for parsing the resume and saving it as structured JSON.
    """
    parser = argparse.ArgumentParser(description="AI Auto Job Hunter - Resume Parser")
    parser.add_argument("--config", default="config/settings.yaml", help="Path to config settings.yaml")
    parser.add_argument("--input", help="Path to input original resume PDF")
    parser.add_argument("--output", help="Path to output structured profile JSON")
    args = parser.parse_args()

    # Load configuration settings
    settings = load_settings(args.config)
    paths_config = settings.get("paths", {})
    llm_config = settings.get("llm", {})

    # Determine paths with precedence: CLI Arg > settings.yaml > Defaults
    pdf_path = args.input or paths_config.get("resume_original") or "/Users/woohelps/Downloads/martin-sun-resume.pdf"
    output_path = args.output or paths_config.get("profile_parsed") or "config/profile.json"
    output_dir = os.path.dirname(output_path)

    # Configure logging level from settings
    log_config = settings.get("logging", {})
    log_level_name = log_config.get("level", "INFO").upper()
    log_level = getattr(logging, log_level_name, logging.INFO)
    logger.setLevel(log_level)

    try:
        # 1. Extract raw text from PDF
        raw_text = extract_text_from_pdf(pdf_path)
        logger.info(f"Raw text extracted successfully. Length: {len(raw_text)}")

        # 2. Parse text with LLM
        parsed_json = parse_resume_with_llm(raw_text, llm_config)

        # 3. Validate with Pydantic model to guarantee schema adherence
        logger.info("Validating structured JSON output with Pydantic model...")
        validated_profile = CandidateProfile(**parsed_json)
        logger.info("Validation succeeded! Pydantic models instantiated perfectly.")

        # Ensure destination directory exists
        if output_dir:
            os.makedirs(output_dir, exist_ok=True)

        # 4. Save to target config file
        with open(output_path, "w", encoding="utf-8") as out_file:
            json.dump(validated_profile.model_dump(), out_file, indent=2, ensure_ascii=False)
        
        logger.info(f"Successfully wrote structured profile to: {output_path}")

    except Exception as err:
        logger.error(f"Error executing resume parser: {err}")
        sys.exit(1)


if __name__ == "__main__":
    main()
