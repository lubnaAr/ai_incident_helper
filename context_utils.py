# context_utils.py

def build_compact_summary(description: str, tokens: list, max_tokens: int = 15) -> str:
    """
    Build a compact summary using the cleaned token list.
    Purpose:
      - Reduce noise
      - Remove stopwords
      - Fit summary into short context window
    """
    if not tokens:
        return description[:120]

    return " ".join(tokens[:max_tokens])


def build_extraction_prompt(raw_text: str, compact_summary: str) -> str:
    """
    Build the LLM prompt with context engineering.
    - Includes the shortened compact summary
    - Includes the raw report text
    - Clearly defines rules for extraction
    """

    return f"""
You are an assistant that extracts structured data from library incident reports.

RAW REPORT:
\"\"\"{raw_text}\"\"\"

COMPACT SUMMARY (for context):
\"\"\"{compact_summary}\"\"\"

Extract ONLY the following fields from the report:

1. "perpetrators"  
   - People who CAUSED or PERFORMED an action.
   - Ignore reporters (Patron reports..., Staff states..., etc.)
   - Do NOT include adjectives like "loud", "angry", etc.

2. "locations"  
   - Real physical places mentioned in the report.
   - Use only exact phrases from the report.
   - Do NOT invent or expand locations.

3. "violations"  
   - The incident type (e.g., fighting, shouting, theft).

IMPORTANT RULES:
- If no person is mentioned at all, return perpetrators = [].
- Do NOT guess or hallucinate.
- Return ONLY valid JSON, no commentary.

Use EXACTLY this JSON format:

{{
  "perpetrators": ["name1", "name2"],
  "locations": ["location1", "location2"],
  "violations": ["label1", "label2"]
}}
"""