"""Core logic: builds prompts from templates and calls the Gemini API."""

import json
import os
import re
from pathlib import Path

from google import genai
from google.genai import types

from templates import OUTPUT_FORMATS, TEMPERATURE_PRESETS, TEMPLATES


def _parse_env_file(path: Path) -> dict:
    """Read a .env file, tolerating BOM / UTF-16 / quotes / spaces around '='."""
    raw = path.read_bytes()
    text = None
    for enc in ("utf-8-sig", "utf-16"):
        try:
            text = raw.decode(enc)
            break
        except UnicodeError:
            continue
    if text is None:
        return {}
    values = {}
    for line in text.splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        if line.lower().startswith("export "):
            line = line[7:].strip()
        name, _, value = line.partition("=")
        value = value.strip().strip("\"'").strip()
        values[name.strip()] = value
    return values


def find_api_key() -> tuple[str | None, list[str]]:
    """Return (key, notes). Looks in the environment, then .env files."""
    notes = []
    key = os.environ.get("GEMINI_API_KEY", "").strip()
    if key:
        return key, ["found in environment variable"]
    here = Path(__file__).resolve().parent
    cwd = Path.cwd().resolve()
    seen = []
    for folder in [here, cwd, *cwd.parents]:
        if folder in seen:
            continue
        seen.append(folder)
        env_path = folder / ".env"
        if env_path.is_file():
            values = _parse_env_file(env_path)
            key = values.get("GEMINI_API_KEY", "").strip()
            if key and key != "":
                return key, [f"found in {env_path}"]
            notes.append(f"{env_path} exists but has no usable GEMINI_API_KEY "
                         f"(names seen: {list(values) or 'none'})")
        else:
            notes.append(f"no .env at {env_path}")
    return None, notes


DEFAULT_MODEL = os.environ.get("GEMINI_MODEL") or "gemini-2.5-flash"


class WritingAssistant:
    def __init__(self, api_key: str | None = None, model: str = DEFAULT_MODEL):
        notes = []
        if not api_key:
            api_key, notes = find_api_key()
        if not api_key:
            raise RuntimeError(
                "No API key found. Looked here:\n  - " + "\n  - ".join(notes)
                + "\nFix: put GEMINI_API_KEY=your_key in a file named exactly "
                  ".env next to assistant.py, then save it."
            )
        self.client = genai.Client(api_key=api_key)
        self.model = model

    # ---------- helpers ----------
    @staticmethod
    def resolve_temperature(value, template_name: str) -> float:
        """Accept None (template default), a preset name, or a number 0.0-2.0."""
        if value is None:
            return TEMPLATES[template_name]["default_temperature"]
        if isinstance(value, str) and value.lower() in TEMPERATURE_PRESETS:
            return TEMPERATURE_PRESETS[value.lower()]
        temp = float(value)
        if not 0.0 <= temp <= 2.0:
            raise ValueError("Temperature must be between 0.0 and 2.0")
        return temp

    @staticmethod
    def build_prompt(template_name: str, fields: dict, output_format: str) -> tuple[str, str]:
        if template_name not in TEMPLATES:
            raise ValueError(f"Unknown template '{template_name}'. Choose from {list(TEMPLATES)}")
        if output_format not in OUTPUT_FORMATS:
            raise ValueError(f"Unknown format '{output_format}'. Choose from {list(OUTPUT_FORMATS)}")

        tpl = TEMPLATES[template_name]
        missing = [f for f in tpl["fields"] if not str(fields.get(f, "")).strip()]
        if missing:
            raise ValueError(f"Missing required fields: {', '.join(missing)}")

        prompt = tpl["prompt"].format(**fields)
        prompt += "\n\n" + OUTPUT_FORMATS[output_format]
        return tpl["system"], prompt

    # ---------- main entry point ----------
    def generate(
        self,
        template_name: str,
        fields: dict,
        temperature=None,
        output_format: str = "markdown",
        max_tokens: int = 2048,
    ) -> str:
        system, prompt = self.build_prompt(template_name, fields, output_format)
        temp = self.resolve_temperature(temperature, template_name)

        config = types.GenerateContentConfig(
            system_instruction=system,
            temperature=temp,
            max_output_tokens=max_tokens,
        )
        if output_format == "json":
            config.response_mime_type = "application/json"

        response = self.client.models.generate_content(
            model=self.model, contents=prompt, config=config
        )
        text = (response.text or "").strip()
        return self._postprocess(text, output_format)

    @staticmethod
    def _postprocess(text: str, output_format: str) -> str:
        """Clean up model output for the chosen format."""
        # Strip accidental code fences around the whole response.
        fenced = re.fullmatch(r"```[a-zA-Z]*\n(.*)\n```", text, flags=re.DOTALL)
        if fenced:
            text = fenced.group(1).strip()
        if output_format == "json":
            try:
                text = json.dumps(json.loads(text), indent=2, ensure_ascii=False)
            except json.JSONDecodeError:
                pass  # return raw text if the model produced invalid JSON
        return text