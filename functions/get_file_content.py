import os

from config import MAX_CHAR_LIMIT


def get_file_content(working_directory: str, file_path: str) -> str:
    abs_wrk_dir: str = os.path.abspath(working_directory)
    tgt_file: str = os.path.abspath(os.path.join(abs_wrk_dir, file_path))
    if not os.path.exists(tgt_file):
        return f'Error: Cannot get contents of "{tgt_file}" as it does not exist'
    if not os.path.isfile(tgt_file):
        return f'Error: File not found or is not a regular file: "{file_path}"'
    if not tgt_file.startswith(abs_wrk_dir):
        return f'Error: Cannot read "{tgt_file}" as it is outside the permitted working directory'
    try:
        with open(tgt_file, "r", encoding="utf-8") as file:
            # TODO handle non-utf-8 files
            content = file.read()
            if len(content) > MAX_CHAR_LIMIT:
                content = (
                    content[:MAX_CHAR_LIMIT]
                    + f'\n[...File "{file_path}" truncated at {MAX_CHAR_LIMIT} characters]'
                )
            return content
    except Exception as e:
        return f'Error: An error occurred while reading "{tgt_file}": {e}'
    # read the file and return its content as a string
