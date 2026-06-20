from __future__ import annotations

import os
from dataclasses import dataclass, field
from pathlib import Path

from dotenv import load_dotenv

load_dotenv()


@dataclass(frozen=True)
class CostConfig:
    input_per_million: float = 0.15
    output_per_million: float = 0.60


@dataclass(frozen=True)
class AppConfig:
    openai_api_key: str = os.getenv("OPENAI_API_KEY", os.getenv("DEEPSEEK_API_KEY", ""))
    openai_model: str = os.getenv("OPENAI_MODEL", os.getenv("DEEPSEEK_MODEL", "gpt-4o-mini"))
    screening_pass_score: float = float(os.getenv("SCREENING_PASS_SCORE", "7.0"))
    max_files_per_batch: int = int(os.getenv("MAX_FILES_PER_BATCH", "50"))
    llm_temperature: float = 0.1
    enable_mock_scoring: bool = os.getenv("ENABLE_MOCK_SCORING", "true").lower() == "true"
    project_root: Path = Path(__file__).resolve().parent
    database_path: Path = field(default_factory=lambda: Path(__file__).resolve().parent / "recruiter_agent.db")
    cost: CostConfig = field(default_factory=CostConfig)
    review_statuses: tuple[str, ...] = ("pending", "pass", "reject", "hold")
    degree_rank: dict[str, int] = field(
        default_factory=lambda: {
            "中专": 1,
            "高中": 1,
            "大专": 2,
            "专科": 2,
            "associate": 2,
            "本科": 3,
            "学士": 3,
            "bachelor": 3,
            "硕士": 4,
            "研究生": 4,
            "master": 4,
            "mba": 4,
            "博士": 5,
            "phd": 5,
            "doctor": 5,
        }
    )
    skill_aliases: dict[str, tuple[str, ...]] = field(
        default_factory=lambda: {
            "python": ("python", "py"),
            "java": ("java",),
            "golang": ("golang", "go"),
            "javascript": ("javascript", "js", "node.js", "nodejs"),
            "typescript": ("typescript", "ts"),
            "sql": ("sql", "mysql", "postgresql", "postgres", "sqlite"),
            "机器学习": ("机器学习", "machine learning", "ml"),
            "深度学习": ("深度学习", "deep learning"),
            "langchain": ("langchain",),
            "langgraph": ("langgraph",),
            "llm": ("llm", "大模型", "gpt", "openai"),
            "数据分析": ("数据分析", "data analysis", "pandas"),
            "爬虫": ("爬虫", "scrapy", "crawler"),
            "产品设计": ("产品设计", "product design"),
            "招聘": ("招聘", "recruiting", "talent acquisition"),
            "streamlit": ("streamlit",),
            "fastapi": ("fastapi",),
            "docker": ("docker", "容器"),
            "aws": ("aws",),
            "excel": ("excel", "spreadsheet"),
            "redis": ("redis",),
            "kubernetes": ("kubernetes", "k8s"),
            "microservices": ("微服务", "microservice", "microservices", "spring cloud"),
        }
    )


CONFIG = AppConfig()
