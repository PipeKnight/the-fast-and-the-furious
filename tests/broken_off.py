"""Break a build off once it has compiled OBJECTS files of the translator; with 0, end it when the game program is translated.

tests/windows_brackets.py starts this through the finished EXE. It uses the build.py of the packaged support files and a made-up program instead of a game."""
from pathlib import Path
import sys
import time

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
import together  # noqa: E402
from check_package import fixture  # noqa: E402

support, work, objects = Path(sys.argv[1]), Path(sys.argv[2]), int(sys.argv[3])
(work / "game").mkdir(parents=True, exist_ok=True)
(work / "game/TEST.ELF").write_bytes(fixture())
(work / "game/disc.json").write_text('{"program": "TEST.ELF"}')
with together.started([sys.executable, "-I", "-X", "utf8", "-B", support / "tools/build.py", "--work", work, "--downloads", support.parent / "downloads",
                       "--jobs", "2", "--cpu", "auto"]) as part:
    while part.poll() is None:
        if objects and sum(f.suffix in (".obj", ".o") for f in (work / "build/CMakeFiles/eerecomp.dir").rglob("*")) >= objects:
            sys.exit(77)
        if not objects and (work / "translation.txt").is_file():
            sys.exit(0)
        time.sleep(0.05)
sys.exit(part.returncode or 1)  # it has to be stopped here, not to end by itself
