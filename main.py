import os, sys, subprocess
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))


def _venv_python(root):
    candidates = [
        os.path.join(root, ".venv", "bin", "python"),
        os.path.join(root, ".venv", "Scripts", "python.exe"),
        os.path.join(root, "venv", "bin", "python"),
        os.path.join(root, "venv", "Scripts", "python.exe"),
    ]
    for py in candidates:
        if os.path.exists(py):
            try:
                same = os.path.samefile(sys.executable, py)
            except Exception:
                same = os.path.realpath(sys.executable) == os.path.realpath(py)
            if not same:
                return py
    return None


def _run():
    from game.game_manager import Game
    Game().run()


def main():
    root = os.path.dirname(os.path.abspath(__file__))
    venv_py = _venv_python(root)

    # Prefer the project's venv when available (avoids broken system pygame/SDL).
    if venv_py and os.environ.get("FISHING_TALES_NO_REEXEC") != "1":
        env = os.environ.copy()
        env["FISHING_TALES_NO_REEXEC"] = "1"
        raise SystemExit(subprocess.call([venv_py, os.path.abspath(__file__), *sys.argv[1:]], env=env))

    try:
        _run()
    except Exception as e:
        err = f"{type(e).__name__}: {e}"
        name = getattr(e, "name", "")
        dep_problem = isinstance(e, (ModuleNotFoundError, ImportError, RuntimeError)) and (
            name in ("pygame", "numpy") or "pygame" in err.lower() or "sdl" in err.lower() or "numpy" in err.lower()
        )
        print("Failed to start Fishing Tales.")
        print(err)
        if dep_problem:
            print()
            print("Install dependencies, then run again:")
            print("  python -m pip install -r requirements.txt")
            print("  python main.py")
            if not venv_py:
                print()
                print("Tip: use the project virtual environment if your system Python has a broken pygame install:")
                print("  python -m venv .venv")
                print("  .venv/bin/pip install -r requirements.txt")
                print("  .venv/bin/python main.py")
        raise SystemExit(1)


if __name__ == "__main__":
    main()
