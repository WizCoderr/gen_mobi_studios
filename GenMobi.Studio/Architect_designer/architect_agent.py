from langchain_core.globals import set_verbose, set_debug

from Architect_designer.architect_prompt import architect_prompt
from core import Plan, TaskPlan, ImplementationTask, init_gemini

set_debug(True)
set_verbose(True)

llm = init_gemini()


def architect_agent(state: dict) -> dict:
    """
    Architect Agent

    Converts a high-level Plan into a structured TaskPlan consisting
    of file-level implementation tasks.
    """

    plan: Plan = state["plan"]

    # ------------------------------------------------
    # Generate structured task plan
    # ------------------------------------------------

    resp: TaskPlan = llm.with_structured_output(TaskPlan).invoke(
        architect_prompt(plan=plan.model_dump_json())
    )

    if resp is None:
        raise ValueError("Architect did not return a valid response.")

    tasks = list(resp.implementation_steps)

    # ------------------------------------------------
    # 1️⃣ Bootstrap step (project initialization)
    # ------------------------------------------------

    bootstrap_task = ImplementationTask(
        filepath="project_setup",
        task_description=(
            "Initialize the Flutter project by running `flutter create app_name`. "
            "Use the run_terminal tool with command `flutter create app_name`. "
            "This must be the first step in the project."
        ),
    )

    tasks.insert(0, bootstrap_task)

    # ------------------------------------------------
    # 2️⃣ Remove duplicate tasks
    # ------------------------------------------------

    seen = set()
    unique_tasks = []

    for task in tasks:
        if task.filepath not in seen:
            seen.add(task.filepath)
            unique_tasks.append(task)

    tasks = unique_tasks

    # ------------------------------------------------
    # 3️⃣ Allowed Flutter project structure
    # ------------------------------------------------

    allowed_prefixes = [
        "lib/",
        "assets/",
        "test/",
        "web/",
    ]

    allowed_root_files = [
        "pubspec.yaml",
        "analysis_options.yaml",
        "README.md",
        "project_setup",
    ]

    # ------------------------------------------------
    # 4️⃣ Filter invalid tasks
    # ------------------------------------------------

    valid_tasks = []
    filtered_tasks = []

    for task in tasks:

        filepath = task.filepath

        valid_prefix = any(filepath.startswith(p) for p in allowed_prefixes)
        valid_root = filepath in allowed_root_files

        if valid_prefix or valid_root:
            valid_tasks.append(task)
        else:
            filtered_tasks.append(task)

    if filtered_tasks:
        print("\n[architect] filtered invalid tasks:")
        for t in filtered_tasks:
            print(" -", t.filepath)

    tasks = valid_tasks

    # ------------------------------------------------
    # 5️⃣ Ensure Flutter code tasks come first
    # ------------------------------------------------

    lib_tasks = [t for t in tasks if t.filepath.startswith("lib/")]
    other_tasks = [t for t in tasks if not t.filepath.startswith("lib/")]

    tasks = [bootstrap_task] + lib_tasks + other_tasks

    # ------------------------------------------------
    # 6️⃣ Prefix paths with app_name/
    # ------------------------------------------------

    project_root = "app_name/"

    for task in tasks:

        if task.filepath == "project_setup":
            continue

        if not task.filepath.startswith(project_root):
            task.filepath = project_root + task.filepath

    # ------------------------------------------------
    # 7️⃣ Remove duplicates again (after reordering)
    # ------------------------------------------------

    seen = set()
    ordered_tasks = []

    for t in tasks:
        if t.filepath not in seen:
            ordered_tasks.append(t)
            seen.add(t.filepath)

    tasks = ordered_tasks

    # ------------------------------------------------
    # 8️⃣ Update response
    # ------------------------------------------------
    resp.implementation_steps = tasks

    print("\n[architect] final task plan:")
    print(resp.model_dump_json(indent=2))

    print("[architect] completed")

    return {"task_plan": resp}