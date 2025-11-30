import subprocess
import textwrap

def call_llm(prompt: str, model: str = "llama3.2") -> str:
    """
    Wrapper for local Ollama model calls.
    - Keeps extraction_agent.py clean
    - Lets you switch models easily
    """

    prompt = textwrap.dedent(prompt).strip()

    result = subprocess.run(
        ["ollama", "run", model],
        input=prompt.encode("utf-8"),
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
    )

    output = result.stdout.decode("utf-8", errors="ignore").strip()

    return output