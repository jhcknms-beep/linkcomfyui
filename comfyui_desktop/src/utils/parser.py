from __future__ import annotations
from pathlib import Path
import pandas as pd


def parse_file(file_path: str) -> list[dict[str, str]]:
    path = Path(file_path)
    if not path.exists():
        raise FileNotFoundError(f"File not found: {file_path}")
    suffix = path.suffix.lower()
    if suffix == ".csv":
        df = pd.read_csv(file_path, dtype=str)
    elif suffix in (".xlsx", ".xls"):
        df = pd.read_excel(file_path, dtype=str)
    else:
        raise ValueError(f"Unsupported file type: {suffix}")
    df = df.fillna("")
    return df.to_dict(orient="records")


def parse_text_lines(text: str) -> list[dict[str, str]]:
    results: list[dict[str, str]] = []
    for line in text.strip().split("\n"):
        line = line.strip()
        if not line:
            continue
        if "|" in line:
            parts = line.split("|", 1)
            results.append({
                "prompt": parts[0].strip(),
                "negative_prompt": parts[1].strip() if len(parts) > 1 else "",
            })
        else:
            results.append({"prompt": line, "negative_prompt": ""})
    return results
