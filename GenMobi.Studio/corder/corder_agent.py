from langchain_core.messages import SystemMessage, HumanMessage, ToolMessage

from corder.corder_prompt import coder_system_prompt
from core import (
    init_gemini,
    CoderState,
    read_files,
    write_files,
    list_files,
    get_current_dir,
    run_terminal,
    edit_file,
    append_file,
)

coder_tools = [
    read_files,
    write_files,
    edit_file,
    append_file,
    list_files,
    get_current_dir,
    run_terminal,
]

tool_map = {t.name: t for t in coder_tools}

# Pass tools so every fallback LLM also gets them bound
llm_with_tools = init_gemini(tools=coder_tools)


def coder_agent(state: dict) -> dict:

    coder_state: CoderState = state.get("coder_state")

    if coder_state is None:
        coder_state = CoderState(
            task_plan=state["task_plan"],
            current_step_idx=0
        )

    steps = coder_state.task_plan.implementation_steps

    # ------------------------------------------------
    # BUILD REPAIR LOGIC
    # ------------------------------------------------

    build_result = state.get("build_result")
    is_failed_build = build_result and getattr(build_result, "status", "") == "failed"
    
    # If all steps are done but build failed, attempt to repair
    if coder_state.current_step_idx >= len(steps) and is_failed_build:
        print(f"[coder] build failed: {build_result.message}. Attempting repair...")
        
        system_prompt = coder_system_prompt()
        repair_prompt = f"""
The previous build failed with the following error. 
Please analyze the error and use your tools to fix the code, configuration, or directory structure.

ERROR TYPE: {build_result.error_type}
MESSAGE: {build_result.message}

STDOUT:
{build_result.stdout}

STDERR:
{build_result.stderr}

Once you have applied fixes, simply stop. Do not say anything else.
"""
        messages = [
            SystemMessage(content=system_prompt),
            HumanMessage(content=repair_prompt)
        ]
        
        response = llm_with_tools.invoke(messages)
        
        # Run tool loop for repair
        iteration = 0
        while getattr(response, "tool_calls", None) and iteration < 5:
            iteration += 1
            tool_results = []
            for call in response.tool_calls:
                tool = tool_map.get(call["name"])
                if tool:
                    try:
                        result = tool.invoke(call["args"])
                        print(f"[coder][repair] executed {call['name']} -> {str(result)[:120]}")
                    except Exception as exc:
                        result = f"ERROR: {exc}"
                    tool_results.append(ToolMessage(content=str(result), tool_call_id=call["id"]))
            
            if not tool_results: break
            messages = messages + [response] + tool_results
            response = llm_with_tools.invoke(messages)

        print("[coder] repair attempt complete. Yielding for re-build.")
        return {
            "coder_state": coder_state,
            "status": "DONE", # We still return DONE so it goes to builder, but now we've actually made changes
            "build_result": None # Clear build result to acknowledge we've tried to fix it
        }

    if coder_state.current_step_idx >= len(steps):
        return {
            "coder_state": coder_state,
            "status": "DONE"
        }

    current_task = steps[coder_state.current_step_idx]

    print(
        f"[coder] executing step {coder_state.current_step_idx + 1}/{len(steps)} -> {current_task.filepath}"
    )

    # ------------------------------------------------
    # PROJECT SETUP
    # ------------------------------------------------

    if current_task.filepath == "project_setup":
        print("[coder] running flutter create")

        result = run_terminal.invoke({
            "command": "flutter create app_name"
        })

        print("[coder] flutter create result:", result)

        coder_state = CoderState(
            task_plan=coder_state.task_plan,
            current_step_idx=coder_state.current_step_idx + 1
        )

        return {
            "coder_state": coder_state,
            "status": "RUNNING"
        }

    # ------------------------------------------------
    # NORMAL IMPLEMENTATION
    # ------------------------------------------------

    existing_content = read_files.invoke({
        "path": current_task.filepath
    })

    system_prompt = coder_system_prompt()

    user_prompt = f"""
Task: {current_task.task_description}
File: {current_task.filepath}

Existing content:
{existing_content}
"""

    messages = [
        SystemMessage(content=system_prompt),
        HumanMessage(content=user_prompt)
    ]

    response = llm_with_tools.invoke(messages)

    # ------------------------------------------------
    # TOOL EXECUTION LOOP
    # ------------------------------------------------

    max_iterations = 5
    iteration = 0

    while getattr(response, "tool_calls", None) and iteration < max_iterations:

        iteration += 1
        tool_results = []

        for call in response.tool_calls:

            tool = tool_map.get(call["name"])

            if tool is None:
                print(f"[coder] invalid tool call: {call['name']}")
                continue

            try:

                result = tool.invoke(call["args"])

                print(
                    f"[coder] executed {call['name']} -> {str(result)[:120]}"
                )

            except Exception as exc:

                result = f"ERROR: {exc}"

            tool_results.append(
                ToolMessage(
                    content=str(result),
                    tool_call_id=call["id"]
                )
            )

        if not tool_results:
            break

        messages = messages + [response] + tool_results

        response = llm_with_tools.invoke(messages)

    # ------------------------------------------------
    # STEP COMPLETE
    # ------------------------------------------------

    coder_state = CoderState(
        task_plan=coder_state.task_plan,
        current_step_idx=coder_state.current_step_idx + 1
    )

    print(
        f"[coder] completed step {coder_state.current_step_idx}/{len(steps)}"
    )

    if coder_state.current_step_idx >= len(steps):
        return {
            "coder_state": coder_state,
            "status": "DONE"
        }

    return {
        "coder_state": coder_state,
        "status": "RUNNING"
    }
