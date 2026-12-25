"""Install the maintained skill bundles from a checkout into a Codex skills directory."""

import argparse
import os
from pathlib import Path
import shutil
from tempfile import TemporaryDirectory
from zipfile import is_zipfile


RESEARCH = (
    "research-cycle",
    "review-experiment",
    "research-decision-closeout",
    "experiment-storage",
    "research-report",
    "reflect-skills",
    "ral-1-0",
)
BUNDLES = {
    "research": RESEARCH,
    "all": (*RESEARCH, "tech-solution-ppt", "deploy-with-vercel"),
}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("bundle", choices=BUNDLES)
    codex_dir = Path(os.environ.get("CODEX_HOME") or Path.home() / ".codex")
    parser.add_argument("--dest", type=Path, default=codex_dir / "skills")
    args = parser.parse_args()
    root = Path(__file__).resolve().parent
    dest = args.dest.expanduser().resolve()
    names = BUNDLES[args.bundle]
    for name in names:
        if not (root / name / "SKILL.md").is_file():
            parser.exit(1, f"Missing skill in checkout: {name}\n")
    if "tech-solution-ppt" in names:
        template = root / "tech-solution-ppt/assets/hkust-gz-technical-template.pptx"
        if not template.is_file() or not is_zipfile(template):
            parser.exit(1, "Missing PPTX data. Run git lfs pull in the checkout.\n")
    conflicts = [name for name in names if os.path.lexists(dest / name)]
    if conflicts:
        parser.exit(1, f"Already installed in {dest}: {', '.join(conflicts)}. "
                       "Use --dest with a fresh directory to compare versions.\n")
    dest.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=dest) as staging:
        for name in names:
            shutil.copytree(root / name, Path(staging) / name,
                            ignore=shutil.ignore_patterns("__pycache__", "*.pyc"))
        for name in names:
            (Path(staging) / name).rename(dest / name)
    print(f"Installed {len(names)} skills in {dest}")


if __name__ == "__main__":
    main()
