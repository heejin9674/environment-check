import subprocess
import sys
from typing import Tuple
from pathlib import Path

try:
    import colorama
    from colorama import Fore, Style
except ImportError:
    print('[-] Colorama not installed; did you install dependencies?')
    exit(1)

basepath = Path(__file__).resolve().parent
git_exists = (basepath / '.git' / 'HEAD').exists()

def check_python_path() -> Tuple[str,bool]:
    try:
        _ = Path(sys.executable).relative_to(basepath)
    except ValueError:
        return f'Not running within a virtual environment! Python path: {sys.executable}', False
    return 'Python running in virtual environment.', True

def check_git_repo() -> Tuple[str, bool]:
    if git_exists:
        return 'Inside a git repository.', True
    else:
        return 'Not inside a git repository. Did you download a .zip instead of cloning?', False

def check_branch_name() -> Tuple[str, bool]:
    if not git_exists:
        return 'Skipped branch check - not in a git repo.', False
    if (basepath / '.git' / 'HEAD').read_text() == 'ref: refs/heads/main\n':
        return 'Still on the main branch! Switch to a new branch (`git switch -c branchname` to create a new branch)', False
    return 'On a non-main branch.', True

def check_env_gitignore() -> Tuple[str, bool]:
    if not git_exists:
        return 'Skipped gitignore check - not in a git repo.', False
    try:
        venv_relpath = Path(sys.executable).relative_to(basepath).parts[0]
    except ValueError:
        return 'No virtual environment active to check in .gitignore!', False
    for line in (basepath / '.gitignore').open():
        possible_paths = [venv_relpath, venv_relpath + '/', venv_relpath + '/*', venv_relpath + '\\', venv_relpath + '\\*']
        if line.strip() in possible_paths:
            return "Virtual environment folder is .gitignore'd", True
    return "Virtual environment folder is not .gitignore'd!", False

def check_push() -> Tuple[str, bool]:
    if not git_exists:
        return 'Skipped git push check - not in a git repo.', False
    try:
        branchname = subprocess.run(['git', 'rev-parse', '--abbrev-ref', 'HEAD'], capture_output=True).stdout.decode().strip()

        local_hash = subprocess.run(['git', 'log', branchname, '-1', '--pretty=%H'], capture_output=True).stdout.decode().strip()
        remote_hash = subprocess.run(['git', 'log', f'origin/{branchname}', '-1', '--pretty=%H'], capture_output=True).stdout.decode().strip()

        if local_hash == remote_hash:
            return "Local branch matches remote branch (push successful).", True
        return "Local branch does not match remote branch. Did you `git push`?", False
    except FileNotFoundError:
        return 'git does not seem to be installed!', False

def check_rushd() -> Tuple[str, bool]:
    try:
        import rushd as rd
        if rd.rootdir != basepath:
            return 'rushd `datadir.txt` found, but is not at the root of this repository!', False

        print(rd.datadir / 'projects')
        if not (rd.datadir / 'projects').exists():
            return "rushd datadir does not point at the OneDrive! Can't find the `projects` folder!", False

        return 'rushd installed with correct datadir set.', True
    except ImportError:
        return 'rushd not installed! Run `pip install rushd`.', False
    except RuntimeError:
        return 'rushd `datadir.txt` not set!', False


if __name__ == '__main__':
    colorama.init()
    for check_name, result in [check_python_path(), check_git_repo(), check_env_gitignore(), check_branch_name(), check_push(), check_rushd()]:
        print(
            Style.DIM + Fore.WHITE + '[' + Style.NORMAL +
            (Fore.GREEN + '+' if result else Fore.RED + '-') +
            Style.DIM + Fore.WHITE + ']' + Style.NORMAL + ' ' + check_name
        )
