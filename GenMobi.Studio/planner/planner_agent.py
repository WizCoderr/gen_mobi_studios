from dotenv import load_dotenv
from langchain_core.globals import set_verbose, set_debug

from core import init_gemini
from planner import ProjectPlan
from planner import planner_prompt

# Load environment
load_dotenv()
llm = init_gemini()
set_debug(True)
set_verbose(True)


def planner_agent(state: dict) -> dict:
    """
    Converts user prompt into a structured Plan.
    """
    user_prompt = state["user_prompt"]
    resp = llm.with_structured_output(ProjectPlan).invoke(
        planner_prompt(user_prompt)
    )
    if resp is None:
        raise ValueError("Planner did not return a valid response.")
    print("[planner] completed")
    print("[planner] planner output:")
    print(resp)
    return {"plan": resp}

