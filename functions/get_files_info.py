import os
from google.genai import types

schema_get_files_info = types.FunctionDeclaration(
    name="get_files_info",
    description="Lists files in a specified directory relative to the working directory, providing file size and directory status",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            "directory": types.Schema(
                type=types.Type.STRING,
                description="Directory path to list files from, relative to the working directory (default is the working directory itself)",
            ),
        },
    ),
)

def get_files_info(working_directory, directory="."):
    try:
        abs_wdir = os.path.abspath(working_directory)
        target_dir = os.path.normpath(os.path.join(abs_wdir, directory))

        is_valid_tar_dir = os.path.commonpath([target_dir, abs_wdir]) == abs_wdir
        if not is_valid_tar_dir:
            return f"    Error: Cannot list '{directory}' as it is outside the permitted working directory"
        
        if not os.path.isdir(target_dir):
            return f'    Error: "{target_dir}" is not a directory'

        target_dir_contents = os.listdir(target_dir)
        to_print = []
        for item in target_dir_contents:
            item_path = os.path.join(target_dir, item)
            to_print.append(f"    - {item}: file_size={os.path.getsize(item_path)} bytes, is_dir={os.path.isdir(item_path)}")
    
        return "\n".join(to_print)
    except Exception as e:
        return f"Error: {e}"