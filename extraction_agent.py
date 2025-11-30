# extraction_agent.py

from dataclasses import dataclass
from typing import List, Dict
from llm_client import call_llm
from context_utils import build_compact_summary, build_extraction_prompt
import json
from datetime import datetime


@dataclass
class ExtractedCase:
    report_id: str
    summary: str
    entities: Dict[str, List[str]]   # {"perpetrators": [...], "locations": [...], "violations": [...]}
    tags: List[str]


class ExtractionAgent:
    def __init__(self):
        pass

    def extract(self, report_id: str, raw_text: str, cleaned_tokens: List[str]) -> ExtractedCase:
        """
        LLM-powered extractor:
        - uses raw_text + compact summary as context
        - returns structured fields: perpetrators, locations, violations
        """
        # 1) Build compact summary from cleaned tokens (context compaction)
        compact = build_compact_summary(raw_text,cleaned_tokens, max_tokens=15)

        # 2) Build prompt using shared rules + compact context
        prompt = build_extraction_prompt(raw_text, compact)

        # 3) Call local LLM
        response_text = call_llm(prompt)

        print("\n==== RAW LLM RESPONSE ====")
        print(response_text)
        print("==== END RAW LLM RESPONSE ====\n")

        # 4) Parse JSON (with a little brace-safety)
        try:
            start = response_text.find("{")
            end = response_text.rfind("}")
            if start != -1:
                if end != -1:
                    json_str = response_text[start:end+1]
                else:
                    json_str = response_text[start:] + "}"
            else:
                json_str = response_text

            data = json.loads(json_str)
        except json.JSONDecodeError:
            print("⚠️ Could not parse JSON from LLM response, using empty entities.")
            data = {"perpetrators": [], "locations": [], "violations": []}

        perpetrators = data.get("perpetrators", []) or []
        locations    = data.get("locations", []) or []
        violations   = data.get("violations", []) or []

        # 5) If no perpetrators at all, assign Unknown_<timestamp>
        if not perpetrators:
            stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            perpetrators = [f"Unknown_{stamp}"]

        # 6) Summary for our case: use compact summary first, fall back to raw text
        summary = compact if compact else raw_text[:160]

        tags = list(dict.fromkeys(cleaned_tokens))

        entities = {
            "perpetrators": perpetrators,
            "locations": locations,
            "violations": violations,
        }

        return ExtractedCase(
            report_id=report_id,
            summary=summary,
            entities=entities,
            tags=tags,
        )