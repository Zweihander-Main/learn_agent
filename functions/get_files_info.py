import os


def get_files_info(working_directory: str, directory: str = ".") -> str:
    abs_wrk_dir = os.path.abspath(working_directory)
    tgt_dir = os.path.abspath(os.path.join(abs_wrk_dir, directory))
    if not os.path.exists(tgt_dir):
        return f'Error: Cannot list "{directory}" as it does not exist'
    if not os.path.isdir(tgt_dir):
        return f'Error: "{directory}" is not a directory'
    if not tgt_dir.startswith(abs_wrk_dir):
        return f'Error: Cannot list "{directory}" as it is outside the permitted working directory'

    try:
        files = os.listdir(tgt_dir)
    except PermissionError:
        return f'Error: Cannot list "{directory}" due to permission issues'

    file_info_arr: list[str] = []
    try:
        for file in files:
            file_path = os.path.join(tgt_dir, file)
            isDir = os.path.isdir(file_path)
            isFile = os.path.isfile(file_path)
            file_size = os.path.getsize(file_path)
            file_info_arr.append(
                f"- {file}: file_size={file_size} bytes, is_dir={isDir}"
            )
            # TODO: symlinks, permissions, reduce info provided
    except Exception as e:
        return f'Error: occurred while listing "{directory}": {e}'
    if not file_info_arr:
        return f'Error: "{directory}" is empty'
    return "\n".join(file_info_arr)
