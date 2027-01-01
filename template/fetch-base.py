"""Fetch the pinned settings and connect this repository's Git and Zsh extensions."""
from pathlib import Path
import re
import subprocess
import tempfile

remote = "https://github.com/Kotaro7750/dotfiles.git"
root = Path(__file__).resolve().parent
commit = (root / "base.ref").read_text().strip()
if not re.fullmatch(r"[0-9a-f]{40}", commit):
    raise SystemExit("base.ref must contain a full commit SHA")

base = root / "base"
if base.exists() and not base.is_symlink():
    raise SystemExit("base is reserved for the settings symlink")

cache = root / ".base"
cache.mkdir(exist_ok=True)
snapshot = cache / commit
with tempfile.TemporaryDirectory(dir=cache) as temp:
    work = Path(temp)
    if not snapshot.exists():
        repo = work / "repo"
        subprocess.run(["git", "init", "--quiet", str(repo)], check=True)

        def git(*args):
            subprocess.run(["git", "-C", str(repo), *args], check=True)

        git("remote", "add", "origin", remote)
        git("fetch", "--depth=1", "--filter=blob:none", "origin", commit)
        git(
            "sparse-checkout", "set", "--no-cone",
            "/config/", "!/config/dot_gitconfig.tmpl", "!/config/dot_zshrc.tmpl",
            "!/config/run_*", "/config/run_onchange_after_install-packages.sh.tmpl",
        )
        git("switch", "--quiet", "--detach", commit)
        source = repo / "config"
        for name in ("gitconfig", "zshrc"):
            if not (source / ".chezmoitemplates" / name).is_file():
                raise SystemExit(f"Missing shared template: {name}")
            (source / f"dot_{name}.tmpl").symlink_to(f"../../../extensions/{name}.tmpl")
        stage = work / "settings"
        stage.mkdir()
        source.rename(stage / "config")
        # The shared config links resolve ../tool against the consumer repository.
        (stage / "tool").symlink_to("../../tool", target_is_directory=True)
        stage.rename(snapshot)

    # Switch only after all files have been fetched successfully.
    link = work / "base"
    link.symlink_to(snapshot.relative_to(root), target_is_directory=True)
    link.replace(base)
