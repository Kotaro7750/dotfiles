"""Create an independent dotfiles repository using a pinned remote configuration."""
import argparse
from pathlib import Path
import shutil
import subprocess

root = Path(__file__).resolve().parents[1]
parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("destination", type=Path)
target = parser.parse_args().destination.resolve()
if target.is_relative_to(root):
    parser.error("Choose a directory outside the source repository")
if target.exists():
    parser.error("Destination already exists")

commit = subprocess.check_output(
    ["git", "-C", str(root), "rev-parse", "HEAD"], text=True
).strip()
for name in ("gitconfig", "zshrc"):
    if subprocess.run(
        ["git", "-C", str(root), "cat-file", "-e", f"{commit}:config/.chezmoitemplates/{name}"],
        stderr=subprocess.DEVNULL,
    ).returncode:
        parser.error(f"Commit config/.chezmoitemplates/{name} before generating a repository")

shutil.copytree(root / "template", target, symlinks=True)
shutil.copy2(root / "tool/install-packages.sh.tmpl", target / "tool")
(target / "base.ref").write_text(commit + "\n")
subprocess.run(["git", "init", str(target)], check=True)
