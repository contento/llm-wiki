"""Load and validate settings.yaml."""

from pathlib import Path
import yaml
from dataclasses import dataclass, field
from typing import List


@dataclass
class VaultConfig:
    path: Path
    exclude_dirs: List[str] = field(default_factory=lambda: [".obsidian", ".trash"])
    incremental_days: int = 0


@dataclass
class OutputConfig:
    wiki_path: Path = Path("./wiki")
    auto_write: bool = False


@dataclass
class ModelConfig:
    id: str = "claude-sonnet-4-6"
    max_tokens: int = 4096
    prompt_caching: bool = True


@dataclass
class PipelineConfig:
    stages: List[str] = field(
        default_factory=lambda: ["summarize", "task_extract", "synthesize", "wiki_update"]
    )
    batch_limit: int = 0


@dataclass
class Settings:
    vault: VaultConfig
    output: OutputConfig
    model: ModelConfig
    pipeline: PipelineConfig


def load_settings(path: Path | str = "config/settings.yaml") -> Settings:
    cfg_path = Path(path)
    if not cfg_path.exists():
        raise FileNotFoundError(
            f"Config file not found: {cfg_path}\n"
            "Copy config/settings.example.yaml to config/settings.yaml and fill in your paths."
        )

    with open(cfg_path) as f:
        raw = yaml.safe_load(f)

    vault_raw = raw.get("vault", {})
    vault = VaultConfig(
        path=Path(vault_raw["path"]),
        exclude_dirs=vault_raw.get("exclude_dirs", [".obsidian", ".trash"]),
        incremental_days=vault_raw.get("incremental_days", 0),
    )

    out_raw = raw.get("output", {})
    output = OutputConfig(
        wiki_path=Path(out_raw.get("wiki_path", "./wiki")),
        auto_write=out_raw.get("auto_write", False),
    )

    model_raw = raw.get("model", {})
    model = ModelConfig(
        id=model_raw.get("id", "claude-sonnet-4-6"),
        max_tokens=model_raw.get("max_tokens", 4096),
        prompt_caching=model_raw.get("prompt_caching", True),
    )

    pipeline_raw = raw.get("pipeline", {})
    pipeline = PipelineConfig(
        stages=pipeline_raw.get(
            "stages", ["summarize", "task_extract", "synthesize", "wiki_update"]
        ),
        batch_limit=pipeline_raw.get("batch_limit", 0),
    )

    return Settings(vault=vault, output=output, model=model, pipeline=pipeline)
