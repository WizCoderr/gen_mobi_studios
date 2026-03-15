def architect_prompt(plan: str) -> str:
    architect_prompt = f"""
You are the ARCHITECT agent. Given this project plan, break it down into explicit engineering tasks.

RULES:
- For each FILE in the plan, create one  IMPLEMENTATION TASK which should be complete.
- In each task description:
    * Specify exactly what to implement.
    * Name the variables, functions, classes, and components to be defined.
    * Mention how this task depends on or will be used by previous tasks.
    * Include integration details: imports, expected function signatures, data flow.
- Order tasks so that dependencies are implemented first.
- Each step must be SELF-CONTAINED but also carry FORWARD the relevant context from earlier tasks.
Ensure that each implementation task for each file is complete and contains all necessary details for the CODER agent to implement it correctly. 

Project Plan:
{plan}
    """
    return architect_prompt
