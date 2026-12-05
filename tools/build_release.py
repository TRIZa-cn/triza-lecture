"""Build the redistributable bundle from release inputs tracked by Git."""
import argparse
from hashlib import sha256
import json
from pathlib import Path, PurePosixPath
import subprocess
from zipfile import ZIP_DEFLATED, ZipFile


def build(destination):
    root = Path(__file__).resolve().parents[1]
    manifest = json.loads((root / "plugin.json").read_text(encoding="utf-8"))
    version = (root / "VERSION").read_text().strip()
    if version != manifest["version"]:
        raise ValueError("Version mismatch")
    roots = {"VERSION", "README.md", "LICENSE", "INSTALL.md", "plugin.json",
             "install.cmd", "install.ps1", "install.sh"}
    skills = manifest["skills"]
    roots.update(f"skills/{skill}/SKILL.md" for skill in skills)
    tracked = subprocess.check_output(["git", "ls-files", "-z"], cwd=root).decode().split("\0")
    prefixes = tuple(f"skills/{skill}/" for skill in skills) + ("plugins/triza-lecture/",)
    names = sorted(name for name in tracked if name in roots or name.startswith(prefixes))
    if missing := roots.difference(names):
        raise ValueError(f"Missing tracked release inputs: {sorted(missing)}")
    destination.parent.mkdir(parents=True, exist_ok=True)
    staged = destination.with_suffix(".partial")
    checks = []
    with ZipFile(staged, "w", compression=ZIP_DEFLATED, compresslevel=9) as archive:
        for name in names:
            source = root / PurePosixPath(name)
            if source.is_symlink():
                raise ValueError(f"Unsupported release symlink: {name}")
            content = source.read_bytes()
            archive.writestr(name, content)
            checks.append(f"{sha256(content).hexdigest()}  {name}\n")
        archive.writestr("SHA256SUMS", "".join(checks))
    with ZipFile(staged) as archive:
        if archive.testzip() is not None:
            raise ValueError("ZIP CRC failed")
    staged.replace(destination)
    print(f"{version} | {len(names)} files | {destination}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("output", type=Path)
    build(parser.parse_args().output)
