"""Exercise the project's actual RUN_ID/CUT entry point without touching a production cut."""

import json
import os
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory

ROOT = Path(__file__).resolve().parents[1]
GRAPHICS = "../../../../../../remotion/src/graphics"
ENTRY = f"""
import {{registerRoot}} from 'remotion';
import '{GRAPHICS}/checks';
import {{Root}} from '{GRAPHICS}/ExampleRoot';
"""
INVALID = f"""
import {{defineGraphics}} from '{GRAPHICS}';
defineGraphics([{{kind: 'pixel', text: 'A&B', x: .5, y: .5, size: 40,
  startMs: 3300000, endMs: 3301000}}]);
"""


def check(run: Path) -> None:
    cut = run / "cut/v01"
    entry = cut / "remotion/index.ts"
    output = cut / "renders/picture.mp4"
    entry.parent.mkdir(parents=True)
    output.parent.mkdir()
    (run / "run.json").write_text("{}")
    public = run / "empty"
    public.mkdir()
    command = ["npm", "--prefix", "remotion", "run", "render", "--", "StyleExample",
               "--frames=30-32", f"--public-dir={public}", "--concurrency=1"]
    env = dict(os.environ, RUN_ID=run.name, CUT="v01")
    for invalid in (True, False):
        entry.write_text(ENTRY + (INVALID if invalid else "") + "registerRoot(Root);\n")
        result = subprocess.run(command, cwd=ROOT, env=env, text=True, stdout=subprocess.PIPE,
                                stderr=subprocess.STDOUT, timeout=180)
        if invalid:
            expected = "Graphic cue 1 at 3300000ms: Error: Unsupported pixel character: &"
            if not result.returncode or expected not in result.stdout or output.exists():
                raise RuntimeError("Expected rejection before rendering\n" + result.stdout[-4000:])
            print("PASS: unsupported character at 55 minutes rejected before registerRoot")
        elif result.returncode:
            raise RuntimeError(result.stdout[-4000:])

    probe = subprocess.check_output(["ffprobe", "-v", "error", "-select_streams", "v:0",
                                     "-count_frames", "-show_entries", "stream=nb_read_frames",
                                     "-of", "json", output])
    if json.loads(probe)["streams"][0]["nb_read_frames"] != "3":
        raise RuntimeError("Expected three decoded frames")
    print("PASS: cue boundaries, capped fades, glyph checks and 3 decoded frames")


if __name__ == "__main__":
    parent = ROOT / "work/ensemble-flow"
    parent.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(prefix="graphics-test-", dir=parent) as folder:
        check(Path(folder))
    print("PASS: temporary cut removed")
