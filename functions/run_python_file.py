import os
import subprocess

from google.genai import types

from config import EXECUTION_TIMEOUT


def run_python_file(working_directory: str, file_path: str, args: list[str] = []):
    abs_wrk_dir: str = os.path.abspath(working_directory)
    tgt_file: str = os.path.abspath(os.path.join(abs_wrk_dir, file_path))
    if not os.path.exists(tgt_file):
        return f'Error: File "{file_path}" not found.'
    if not os.path.isfile(tgt_file):
        return f'Error: File not found or is not a regular file: "{file_path}"'
    if not tgt_file.startswith(abs_wrk_dir):
        return f'Error: Cannot execute "{file_path}" as it is outside the permitted working directory'
    if not tgt_file.endswith(".py"):
        return f'Error: "{file_path}" is not a Python file.'

    return_string = ""
    try:
        result = subprocess.run(
            ["python", tgt_file] + args,
            capture_output=True,
            text=True,
            cwd=abs_wrk_dir,
            timeout=EXECUTION_TIMEOUT,
        )
        stdout = result.stdout.strip()
        stderr = result.stderr.strip()
        exit_code = result.returncode
        if exit_code != 0:
            return_string += f"Process exited with code {exit_code}.\n"
        if stdout:
            return_string += f"STDOUT:\n{stdout}\n"
        else:
            return_string += "No output produced.\n"
        if stderr:
            return_string += f"STDERR:\n{stderr}\n"
    except subprocess.TimeoutExpired:
        return_string += f"Error: Execution of '{file_path}' timed out after {EXECUTION_TIMEOUT} seconds.\n"
    except Exception as e:
        return_string += f"Error: executing Python file: {e}"
    return return_string.strip()


schema_run_python_file = types.FunctionDeclaration(
    name="run_python_file",
    description="Execute a specified Python file within the working directory and return its output from the interpreter.",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            "file_path": types.Schema(
                type=types.Type.STRING,
                description="The relative path to the file to execute from the working directory.",
            ),
            "args": types.Schema(
                type=types.Type.ARRAY,
                items=types.Schema(
                    type=types.Type.STRING,
                    description="Optional list of arguments to pass to the Python file.",
                ),
                description="Optional list of arguments to pass to the Python file.",
                default=[],
            ),
        },
        required=["file_path"],
    ),
)
