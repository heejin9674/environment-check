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

def check_env_gitignore() -> Tuple[str, bool]:
    if not git_exists:
        return 'Skipped gitignore check - not in a git repo.', False
    return '', False

def check_push() -> Tuple[str, bool]:
    return '', False

def check_rushd() -> Tuple[str, bool]:
    try:
        import rushd as rd
        return 'rushd installed.', True
    except ImportError:
        return 'rushd not installed!', False


if __name__ == '__main__':
    colorama.init()
    for check_name, result in [check_python_path(), check_git_repo(), check_env_gitignore(), check_rushd()]:
        print(
            Style.DIM + Fore.WHITE + '[' + Style.NORMAL +
            (Fore.GREEN + '+' if result else Fore.RED + '-') +
            Style.DIM + Fore.WHITE + ']' + Style.NORMAL + ' ' + check_name
        )
