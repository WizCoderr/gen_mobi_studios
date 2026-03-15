import subprocess
from pathlib import Path
from typing import Tuple

from langchain_core.tools import tool

# ---------------------------------------------------
# Project Workspace Setup
# ---------------------------------------------------

PROJECT_DIRECTORY = Path("generated_project").resolve()
PROJECT_DIRECTORY.mkdir(parents=True, exist_ok=True)


def init_project_root():
    """
    Ensure the workspace directory exists.
    """
    PROJECT_DIRECTORY.mkdir(parents=True, exist_ok=True)
    return str(PROJECT_DIRECTORY)


# ---------------------------------------------------
# Security: Prevent Path Traversal
# ---------------------------------------------------

def safe_path_for_project(path: str) -> Path:
    """
    Ensure paths stay inside the generated project directory.
    """

    root = PROJECT_DIRECTORY
    resolved = (root / path).resolve()

    if not str(resolved).startswith(str(root)):
        raise ValueError("Attempted access outside project workspace")

    return resolved


# ---------------------------------------------------
# Internal File Operations
# ---------------------------------------------------

def _write_file_internal(path: str, content: str) -> str:

    p = safe_path_for_project(path)

    p.parent.mkdir(parents=True, exist_ok=True)

    p.write_text(content, encoding="utf-8")

    return f"WROTE {p}"


def _read_file_internal(path: str) -> str:

    p = safe_path_for_project(path)

    if not p.exists():
        return ""

    return p.read_text(encoding="utf-8")


def _list_files_internal(directory: str = ".") -> str:

    p = safe_path_for_project(directory)

    if not p.exists():
        return "Directory does not exist"

    if not p.is_dir():
        return f"{directory} is not a directory"

    files = [
        str(f.relative_to(PROJECT_DIRECTORY))
        for f in p.glob("**/*")
        if f.is_file()
    ]

    if not files:
        return "No files found"

    return "\n".join(files)


# ---------------------------------------------------
# File Editing Utilities
# ---------------------------------------------------

def _edit_file_internal(path: str, old_text: str, new_text: str) -> str:
    """
    Replace part of a file's content.
    """

    p = safe_path_for_project(path)

    if not p.exists():
        return f"ERROR: File {path} does not exist."

    content = p.read_text(encoding="utf-8")

    if old_text not in content:
        return "ERROR: Target text not found in file."

    updated_content = content.replace(old_text, new_text)

    p.write_text(updated_content, encoding="utf-8")

    return f"UPDATED {p}"


def _append_file_internal(path: str, content: str) -> str:
    """
    Append content to a file.
    """

    p = safe_path_for_project(path)

    if not p.exists():
        return f"ERROR: File {path} does not exist."

    existing = p.read_text(encoding="utf-8")

    updated = existing + "\n\n" + content

    p.write_text(updated, encoding="utf-8")

    return f"APPENDED {p}"


# ---------------------------------------------------
# Internal Terminal Runner
# ---------------------------------------------------

def _run_terminal_internal(
    command: str,
    cwd: str = "",
    timeout: int = 600
) -> Tuple[int, str, str]:

    working_dir = safe_path_for_project(cwd) if cwd else PROJECT_DIRECTORY

    try:
        result = subprocess.run(
            command,
            shell=True,
            cwd=str(working_dir),
            capture_output=True,
            text=True,
            timeout=timeout,
        )

        return result.returncode, result.stdout, result.stderr

    except subprocess.TimeoutExpired:
        return -1, "", "Command timed out"


# ---------------------------------------------------
# File System Tools
# ---------------------------------------------------

@tool
def write_files(path: str, content: str) -> str:
    """
    Write content to a file inside the project workspace.
    """
    return _write_file_internal(path, content)


@tool
def read_files(path: str) -> str:
    """
    Read contents of a file inside the project workspace.
    """
    return _read_file_internal(path)


@tool
def edit_file(path: str, old_text: str, new_text: str) -> str:
    """
    Replace part of a file.
    Use this when modifying a specific section of a file instead of rewriting it entirely.
    """
    return _edit_file_internal(path, old_text, new_text)


@tool
def append_file(path: str, content: str) -> str:
    """
    Append new content to the end of an existing file.
    """
    return _append_file_internal(path, content)


@tool
def list_files(directory: str = ".") -> str:
    """
    List all files inside a directory within the project root.
    """
    return _list_files_internal(directory)


@tool
def get_current_dir() -> str:
    """
    Return the project workspace directory.
    """
    return str(PROJECT_DIRECTORY)


# ---------------------------------------------------
# Terminal Tool
# ---------------------------------------------------

@tool
def run_terminal(command: str, cwd: str = "", timeout: int = 600) -> Tuple[int, str, str]:
    """
    Execute a shell command inside the project workspace.
    """
    return _run_terminal_internal(command, cwd, timeout)


# ---------------------------------------------------
# Flutter Builder Tools
# ---------------------------------------------------

@tool
def run_flutter_command(
    command: str,
    cwd: str = "",
    timeout: int = 1200
) -> Tuple[int, str, str]:
    """
    Run Flutter or Dart commands safely.

    Allowed commands must start with:
    - flutter
    - dart
    """

    allowed_prefixes = ["flutter ", "dart "]

    if not any(command.strip().startswith(prefix) for prefix in allowed_prefixes):
        raise ValueError("Only Flutter or Dart commands are allowed.")

    return _run_terminal_internal(command, cwd, timeout)


# ---------------------------------------------------
# Atomic Flutter Tools (Best for Agents)
# ---------------------------------------------------

@tool
def flutter_pub_get() -> Tuple[int, str, str]:
    """
    Install Flutter dependencies.
    """
    return _run_terminal_internal("flutter pub get")


@tool
def flutter_analyze() -> Tuple[int, str, str]:
    """
    Analyze Flutter project for issues.
    """
    return _run_terminal_internal("flutter analyze")


@tool
def flutter_build_apk() -> Tuple[int, str, str]:
    """
    Build Flutter APK.
    """
    return _run_terminal_internal("flutter build apk")


@tool
def flutter_test() -> Tuple[int, str, str]:
    """
    Run Flutter tests.
    """
    return _run_terminal_internal("flutter test")