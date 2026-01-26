import os, subprocess
from google.genai import types

schema_run_python_file = types.FunctionDeclaration(
    name="run_python_file",
    description="Run a python file within the working directory and return the output or errors when they exist.",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            "file_path": types.Schema(
                type=types.Type.STRING,
                description="A path to a file"
            ),
            "args": types.Schema(
                type=types.Type.ARRAY,
                description="Optional command line arguments to pass into the Python file",
                items=types.Schema(type=types.Type.STRING),
            )
        },
    ),
)

def run_python_file(working_directory, file_path, args=None):
    try:
        abs_working_dir = os.path.abspath(working_directory)
        # Still sort of iffy on this
        abs_file_path = os.path.normpath(os.path.join(abs_working_dir, file_path)) 
        if not os.path.commonpath([abs_working_dir, abs_file_path]) == abs_working_dir:
            return f'Error: Cannot execute "{file_path}" as it is outside the permitted working directory'
        
        if not os.path.isfile(abs_file_path):
            return f'Error: "{file_path}" does not exist or is not a regular file'
        
        if not abs_file_path.endswith(".py"):
            return f'Error: "{file_path}" is not a Python file'

        command = ["python", abs_file_path]
        if args is not None:
            command.extend(args) # append vs extend?

        completed_process = subprocess.run(command, capture_output=True, cwd=abs_working_dir, text=True, timeout=30)
        output_str = ""
        if completed_process.returncode != 0:
            output_str += f"Process exited with code {completed_process.returncode}"
        if completed_process.stdout == "" and completed_process.stderr == "":
            output_str += "No output produced"
        else:
            output_str += f"STDOUT: {completed_process.stdout}"
            output_str += f"STDERR: {completed_process.stderr}"
        return output_str
    except Exception as e:
        return f"Error: executing Python file: {e}"
