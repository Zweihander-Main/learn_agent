import os


def write_file(working_directory: str, file_path: str, content: str):
    abs_wrk_dir: str = os.path.abspath(working_directory)
    tgt_file: str = os.path.abspath(os.path.join(abs_wrk_dir, file_path))
    if not tgt_file.startswith(abs_wrk_dir):
        return f'Error: Cannot write to "{tgt_file}" as it is outside the permitted working directory'

    if not os.path.exists(tgt_file):
        try:
            os.makedirs(os.path.dirname(tgt_file), exist_ok=True)
        except Exception as e:
            return f'Error: Cannot create directory for "{tgt_file}": {e}'

    try:
        with open(tgt_file, "w", encoding="utf-8") as file:
            char_written = file.write(content)
    except Exception as e:
        return f'Error: Cannot create file "{tgt_file}": {e}'

    return f'Successfully wrote to "{file_path}" ({char_written} characters written)'
