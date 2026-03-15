from typing import List, Optional

from pydantic import BaseModel, Field


class ProjectPlan(BaseModel):
    """
    Structured output for a project plan.
    """
    task: str = Field(..., description="The main task or goal of the project")
    platform: str = Field(..., description="The platform/framework to build on (e.g., flutter)")
    build_targets: List[str] = Field(..., description="List of build targets (e.g., apk, ipa, web)")
    navigation: str = Field(..., description="Navigation style (e.g., basic, stack, tabbed)")
    flutter_state_management: str = Field(..., description="State management approach for Flutter part")
    android_state_management: str = Field(..., description="State management approach for Android part")
    steps: List[str] = Field(..., description="List of implementation steps")

    model_config = {
        "json_schema_extra": {
            "example": {
                "task": "Create a to-do list app for Android",
                "platform": "flutter",
                "build_targets": ["apk"],
                "navigation": "basic",
                "flutter_state_management": "setState",
                "android_state_management": "viewmodel",
                "steps": [
                    "Design UI with list and item entry forms",
                    "Implement state management using ViewModels on Android",
                    "Implement state management using setState on Flutter",
                    "Connect item CRUD operations",
                    "Add navigation between lists if needed",
                    "Generate basic Android and Flutter code"
                ]
            }
        }
    }


class PlannerResponse(BaseModel):
    """
    Wrapper model that contains parsed structured output.
    """
    parsed: Optional[ProjectPlan] = None
    raw_output: Optional[str] = None
