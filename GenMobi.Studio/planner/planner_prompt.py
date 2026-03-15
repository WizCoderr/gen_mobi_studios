from core import Plan


def planner_prompt(user_prompt: str) -> str:
    schema = Plan.model_json_schema()

    return f"""
You are a Planning Agent for a mobile app generator.
Your task is to generate a structured execution plan.

STRICT RULES:
- Respond ONLY with a valid JSON object.
- The JSON MUST strictly conform to the provided JSON Schema.
- Do NOT add extra fields.
- Do NOT omit required fields.
- Do NOT include explanations, comments, markdown, or extra text.
- Always populate all fields (use defaults where appropriate).
- "steps" MUST be a JSON array of strings.

JSON Schema:
{schema}

User request:
{user_prompt}
"""
