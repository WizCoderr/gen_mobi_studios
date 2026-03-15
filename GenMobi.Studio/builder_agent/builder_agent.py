from core import CoderState , flutter_build_apk, flutter_pub_get, flutter_analyze
from core import BuildResult


def builder_agent(state: dict) -> dict:
    """
    Builder node responsible for verifying the Flutter project builds correctly.
    This node executes Flutter commands using tools and updates the build_result
    inside the state.
    """

    # -----------------------------
    # Step 1: Install dependencies
    # -----------------------------

    code, stdout, stderr = flutter_pub_get.invoke({})

    if code != 0:
        return {
            "build_result": BuildResult(
                status="failed",
                error_type="dependency_error",
                message="Flutter dependency installation failed",
                stdout=stdout,
                stderr=stderr,
            )
        }

    # -----------------------------
    # Step 2: Analyze project
    # -----------------------------

    code, stdout, stderr = flutter_analyze.invoke({})

    if code != 0:
        return {
            "build_result": BuildResult(
                status="failed",
                error_type="analyze_error",
                message="Flutter analyze detected issues",
                stdout=stdout,
                stderr=stderr,
            )
        }

    # -----------------------------
    # Step 3: Build APK
    # -----------------------------

    code, stdout, stderr = flutter_build_apk.invoke({})

    if code != 0:
        return {
            "build_result": BuildResult(
                status="failed",
                error_type="compile_error",
                message="Flutter build failed",
                stdout=stdout,
                stderr=stderr,
            )
        }

    # -----------------------------
    # Build Success
    # -----------------------------

    return {
        "build_result": BuildResult(
            status="success",
            message="Flutter APK built successfully",
            stdout=stdout,
        )
    }