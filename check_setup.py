"""Check that this computer is ready to run the chatbot.

Run it from the project folder:  python check_setup.py
"""

import subprocess
import sys
import time
from importlib.metadata import PackageNotFoundError, version

from src import config

PACKAGES = [
    "starlette", "uvicorn", "ollama", "sentence-transformers", "transformers",
    "torch", "faiss-cpu", "numpy", "owlready2", "jdk4py", "pypdf",
]

problems = []


def report(ok, name, detail, needed=True):
    """Print one line, and remember it if something needed is missing."""
    mark = "OK  " if ok else ("FAIL" if needed else "NOTE")
    print(f"[{mark}] {name}: {detail}")
    if not ok and needed:
        problems.append(name)


def check_python():
    found = f"{sys.version_info.major}.{sys.version_info.minor}"
    report(found == "3.12", "Python", found)


def check_packages():
    missing = []
    for package in PACKAGES:
        try:
            version(package)
        except PackageNotFoundError:
            missing.append(package)
    detail = "missing " + ", ".join(missing) if missing else f"all {len(PACKAGES)} installed"
    report(not missing, "Packages", detail)


def check_java():
    try:
        import jdk4py
        result = subprocess.run([str(jdk4py.JAVA), "-version"],
                                capture_output=True, text=True, timeout=30)
        lines = [line for line in result.stderr.splitlines() if "version" in line]
        report(result.returncode == 0, "Java for the reasoner",
               lines[0] if lines else "no version shown")
    except Exception as error:
        report(False, "Java for the reasoner", error)


def check_downloads():
    from huggingface_hub import try_to_load_from_cache

    def is_downloaded(model, names):
        return any(isinstance(try_to_load_from_cache(model, name), str) for name in names)

    weights = ["model.safetensors", "pytorch_model.bin"]
    for name, model, needed in (
            ("Embedding model", config.EMBEDDING_MODEL, True),
            ("Translation model", config.TRANSLATION_MODEL, False)):
        found = is_downloaded(model, weights)
        report(found, name,
               "downloaded" if found else f"run: hf download {model}", needed)


def check_index():
    found = (config.INDEX_DIR / "index.faiss").exists()
    report(found, "Search index",
           "built" if found else "run: python -m src.ingest")


def check_ollama():
    try:
        import ollama
        start = time.perf_counter()
        reply = ollama.chat(
            model=config.LLM_MODEL,
            messages=[{"role": "user", "content": "Reply with the single word: ready"}],
            options=config.LLM_OPTIONS,
        )
        seconds = time.perf_counter() - start
        report(True, "Ollama", f"{config.LLM_MODEL} said "
               f"'{reply.message.content.strip()}' in {seconds:.1f} s")

        for model in ollama.ps().models:
            if model.model == config.LLM_MODEL and model.size:
                share = 100 * (model.size_vram or 0) / model.size
                report(share > 0, "Graphics card",
                       f"{share:.0f}% of the model is on the GPU", needed=False)
    except Exception as error:
        report(False, "Ollama", error)


if __name__ == "__main__":
    check_python()
    check_packages()
    check_java()
    check_downloads()
    check_index()
    check_ollama()
    print()
    if problems:
        print("Fix these first:", ", ".join(problems))
        sys.exit(1)
    print("Ready. Start the chatbot with: python app.py")
