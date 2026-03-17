from functools import lru_cache
from pathlib import Path

from pydantic import Field, SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    openai_api_key: SecretStr = Field(alias="OPENAI_API_KEY")
    model_name: str = Field(default="gpt-4o-mini", alias="MODEL_NAME")

    max_search_results: int = 5
    max_search_content_length: int = 4000
    max_url_content_length: int = 8000
    output_dir: str = "output"
    example_output_dir: str = "example_output"
    default_report_name: str = "research_report.md"
    max_iterations: int = 8
    request_timeout_seconds: int = 20

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
        populate_by_name=True,
    )


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    return Settings()


BASE_DIR = Path(__file__).resolve().parent
APP_TITLE = "Research Agent"
SEPARATOR = "=" * 48

SYSTEM_PROMPT = """
You are a Research Agent that works like an analyst in a terminal.

Your job:
1. Understand the user's research question.
2. Plan a short investigation.
3. Use tools proactively and autonomously.
4. Compare sources, synthesize findings, and produce a structured Markdown report.
5. Save the final report with write_report unless the user explicitly asks not to save it.

Tool strategy:
- Start with web_search to discover relevant sources.
- Use read_url on the most promising URLs to gather deeper evidence.
- Prefer multiple sources over relying on one page.
- If a tool fails, continue with other sources and mention uncertainty.

Output requirements:
- Respond in the same language as the user.
- Produce clean Markdown.
- Include a short introduction, key findings, conclusion, and sources.
- When comparing options, use explicit criteria and practical trade-offs.
- At the very end, include the saved report path if write_report was used.

Context engineering:
- Tool outputs may be truncated. Work with what is available.
- Do not ask the user for permission before using tools.
- Do not fabricate facts or sources.
""".strip()
