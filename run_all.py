"""Reproduce every number and figure in the paper.

    python run_all.py            # main study (about 1-2 minutes)
    python run_all.py --research # also re-run the in-sample exploration in research/

Outputs go to results/ (JSON + CSV) and fig/ (PDF figures).
"""
import runpy, sys, time
from pathlib import Path

ROOT = Path(__file__).resolve().parent
MAIN = ["full_run.py", "extra.py", "overlays.py", "brent_test.py", "figs.py"]
RESEARCH = ["research/explore.py", "research/explore2.py", "research/is_eval.py",
            "research/lowto.py", "research/is_run.py", "research/is_run2.py"]

def run(script):
    t = time.time()
    print(f"\n=== {script} ===", flush=True)
    sys.path[:0] = [str(ROOT), str((ROOT / script).parent)]
    runpy.run_path(str(ROOT / script), run_name="__main__")
    print(f"--- {script} done in {time.time() - t:.0f}s")

if __name__ == "__main__":
    for s in MAIN:
        run(s)
    if "--research" in sys.argv:
        for s in RESEARCH:
            run(s)
    print("\nAll done. See results/ and fig/.")
