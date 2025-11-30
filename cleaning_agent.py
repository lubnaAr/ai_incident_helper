# cleaning_agent.py
import html
import re
from typing import List


STOPWORDS = {
    "a", "an", "the", "and", "or", "but",
    "of", "for", "to", "in", "on", "at",
    "is", "are", "was", "were", "be", "been",
    "this", "that", "these", "those",
    "who", "whom", "whose", "what", "which",
    "i", "you", "he", "she", "it", "we", "they",
    "do", "does", "did",
    "not", "no",
}


class CleaningResult:
    def __init__(self, cleaned_text, tokens, dropped_tokens, debug_steps):
        self.cleaned_text = cleaned_text
        self.tokens = tokens
        self.dropped_tokens = dropped_tokens   # things removed as stopwords/possessives/single letters
        self.debug_steps = debug_steps         # list of (step_name, value)


class CleaningAgent:
    def __init__(self):
        pass

    def _log_step(self, debug_steps, name, value):
        debug_steps.append((name, value))

    def clean(self, text: str) -> CleaningResult:
        debug_steps = []
        dropped_tokens: List[str] = []

        # 1) Raw input
        self._log_step(debug_steps, "raw_input", text)

        # 2) HTML decode (&amp;, &#039;, etc.)
        text = html.unescape(text)
        self._log_step(debug_steps, "after_html_unescape", text)

        # 3) Normalize curly quotes/apostrophes to straight '
        text = text.replace("’", "'").replace("‘", "'")
        self._log_step(debug_steps, "after_normalizing_apostrophes", text)

        # 4) Normalize whitespace
        text = re.sub(r"\s+", " ", text).strip()
        self._log_step(debug_steps, "after_whitespace_normalization", text)

        # 5) Strip unprintable characters (but don't log per char)
        text = "".join(ch for ch in text if 32 <= ord(ch) <= 255)
        self._log_step(debug_steps, "after_unprintables", text)

        # 6) Strip punctuation BUT keep:
        #    - letters/digits/underscore (\w)
        #    - apostrophes inside words (')
        #    - spaces
        text = re.sub(r"[^\w' ]+", " ", text)
        self._log_step(debug_steps, "after_punctuation_strip", text)

        # 7) Split into word tokens (by whitespace, not characters)
        tokens = text.split()
        self._log_step(debug_steps, "tokens_initial", tokens)

        # 8) Handle possessives: John's -> John, Connor's -> Connor
        processed_tokens = []
        for tok in tokens:
            t = tok.strip()
            if not t:
                continue

            if t.lower().endswith("'s"):
                # drop the 's part
                base = t[:-2]
                dropped_tokens.append(t)   # original with 's
                if base:
                    processed_tokens.append(base)
            elif t.lower().endswith("'d"):
                base = t[:-2]
                dropped_tokens.append(t)
                if base:
                    processed_tokens.append(base)
            else:
                processed_tokens.append(t)

        self._log_step(debug_steps, "tokens_after_possessives", processed_tokens)

        # 9) Lowercase for indexing
        lower_tokens = [t.lower() for t in processed_tokens]

        # 10) Remove stopwords and single-character noise
        final_tokens = []
        for t in lower_tokens:
            if t in STOPWORDS:
                dropped_tokens.append(t)
                continue
            if len(t) == 1:
                dropped_tokens.append(t)
                continue
            final_tokens.append(t)

        cleaned_text = " ".join(final_tokens)
        self._log_step(debug_steps, "final_tokens", final_tokens)
        self._log_step(debug_steps, "final_cleaned_text", cleaned_text)

        return CleaningResult(
            cleaned_text=cleaned_text,
            tokens=final_tokens,
            dropped_tokens=dropped_tokens,
            debug_steps=debug_steps,
        )