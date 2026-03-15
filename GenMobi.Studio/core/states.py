from typing import Optional, List, Literal

from pydantic import BaseModel, Field, ConfigDict
from typing_extensions import TypedDict


# ---------------------------------------------------
# File Metadata
# ---------------------------------------------------

class File(BaseModel):
    path: str = Field(description="Path to the file that will be created or modified.")
    purpose: str = Field(description="Purpose of the file.")
    model_config = ConfigDict(extra="forbid")


# ---------------------------------------------------
# Planner Output
# ---------------------------------------------------

class Plan(BaseModel):
    task: str
    platform: str = "flutter"
    build_targets: List[str] = Field(
        default_factory=lambda: ["apk"]
    )
    navigation: str = "basic"
    flutter_state_management: str = "setState"
    android_state_management: str = "viewmodel"
    steps: List[str]
    model_config = ConfigDict(extra="forbid")


# ---------------------------------------------------
# Architect Output
# ---------------------------------------------------

class ImplementationTask(BaseModel):
    filepath: str = Field(
        description="Path to the file that will be created or modified. the main path is ./generated_project/app_name")
    task_description: str
    model_config = ConfigDict(extra="forbid")


class TaskPlan(BaseModel):
    implementation_steps: List[ImplementationTask]
    model_config = ConfigDict(extra="allow")


# ---------------------------------------------------
# Builder Result
# ---------------------------------------------------

class BuildResult(BaseModel):
    status: Literal["success", "failed"]

    message: Optional[str] = None
    error_type: Optional[str] = None
    log: Optional[str] = None

    stdout: Optional[str] = None
    stderr: Optional[str] = None

    artifact_path: Optional[str] = None

    model_config = ConfigDict(extra="forbid")


# ---------------------------------------------------
# Coder State
# ---------------------------------------------------

class CoderState(BaseModel):
    task_plan: TaskPlan

    current_step_idx: int = 0

    current_file_content: Optional[str] = None

    build_result: Optional[BuildResult] = None

    model_config = ConfigDict(extra="allow")


# ---------------------------------------------------
# Graph State
# ---------------------------------------------------

class AppState(TypedDict, total=False):
    user_prompt: str
    plan: Plan
    task_plan: TaskPlan
    coder_state: CoderState
    status: str
    build_result: BuildResult