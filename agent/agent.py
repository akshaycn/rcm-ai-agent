from dotenv import load_dotenv
from openai import OpenAI, RateLimitError, APIError

load_dotenv()

client = OpenAI()

def generate_rca(issue: str, category: str, resolution: str, validation_steps: list[str]) -> str:
    validation_text = "\n".join(f"- {step}" for step in validation_steps)

    prompt = f"""
You are an Oracle Health RCM triage assistant.

Issue: {issue}
Category: {category}
Likely Resolution: {resolution}

Validation Steps:
{validation_text}

Write:
1. A short root cause analysis
2. A concise next-action checklist
3. A 2-3 sentence summary for a support handoff
"""

    try:
        response = client.responses.create(
            model="gpt-5",
            input=prompt,
        )
        return response.output_text

    except (RateLimitError, APIError) as e:
        return f"""OpenAI request failed.

Error: {e}

Fallback RCA:
The issue appears to be related to {category.lower()}. Based on the incident history, the likely fix is {resolution.lower()}.

Validation Steps:
{validation_text}
"""