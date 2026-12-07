"""Build the redistributable bundle from release inputs tracked by Git."""
import argparse
from hashlib import sha256
from io import BytesIO
import json
from pathlib import Path, PurePosixPath
from struct import pack
import subprocess
from zipfile import ZIP_DEFLATED, ZipFile
from zlib import compress, crc32


def as_json(value):
    return (json.dumps(value, ensure_ascii=False, indent=2) + "\n").encode()


def png_icon():
    """Draw a small document icon for Doubao's 512-pixel manifest icon."""
    def chunk(kind, payload):
        return pack(">I", len(payload)) + kind + payload + pack(">I", crc32(kind + payload))

    rows = []
    for y in range(512):
        row = bytearray([0])
        for x in range(512):
            color = b"\x17\x4f\x51"
            if 116 <= x < 396 and 96 <= y < 416:
                color = b"\xf4\xf8\xf5"
            if 155 <= x < 355 and (148 <= y < 169 or 214 <= y < 235 or 280 <= y < 301):
                color = b"\x17\x4f\x51"
            row.extend(color)
        rows.append(row)
    return (b"\x89PNG\r\n\x1a\n"
            + chunk(b"IHDR", pack(">IIBBBBB", 512, 512, 8, 2, 0, 0, 0))
            + chunk(b"IDAT", compress(b"".join(rows)))
            + chunk(b"IEND", b""))


def adapters(manifest, skill_text, license_text):
    version = manifest["version"]
    entry = manifest["portable"]["entry"]
    _, frontmatter, body = skill_text.decode().split("---", 2)
    if f'version: "{version}"' not in frontmatter:
        raise ValueError("Portable skill version differs from VERSION")
    identity = {
        "name": manifest["name"], "version": version, "license": "MIT",
        "description": manifest["description"], "repository": "https://github.com/TRIZa-cn/triza-lecture",
    }
    label = "TRIZa 通俗讲解"
    catalog = {
        "name": "triza-local",
        "interface": {"displayName": "TRIZa 本地插件"},
        "plugins": [{
            "name": manifest["name"], "source": {"source": "local", "path": "./plugins/triza-lecture"},
            "policy": {"installation": "AVAILABLE", "authentication": "ON_INSTALL"},
            "category": "Productivity",
        }],
    }
    doubao_manifest = {
        "$schema": "https://agent-plugins.org/schemas/1.0.0/plugin.schema.json",
        **identity,
        "extensions": {"com.doubao": {
            "icon": "./com.doubao/assets/icon.png",
            "displayName": {"zh": label, "en": "TRIZa Plain Language"},
            "displayDescription": {"zh": "保留事实和条件，把复杂内容写清楚。", "en": "Explain and rewrite complex drafts clearly."},
        }},
    }
    doubao = BytesIO()
    with ZipFile(doubao, "w", ZIP_DEFLATED) as archive:
        archive.writestr("plugin.json", as_json(doubao_manifest))
        archive.writestr(entry, skill_text)
        archive.writestr("com.doubao/assets/icon.png", png_icon())
        archive.writestr("LICENSE", license_text)
    skill_archive = BytesIO()
    with ZipFile(skill_archive, "w", ZIP_DEFLATED) as archive:
        archive.writestr("SKILL.md", skill_text)
        archive.writestr("LICENSE", license_text)
    plugin_root = "codex-marketplace/plugins/triza-lecture/"
    return {
        manifest["portable"]["chat"]: (
            f"# 在聊天中使用 TRIZa 通俗讲解 {version}\n\n"
            "复制下方说明，再把文稿贴在后面或作为附件发送。\n\n"
            "请读完这份说明后，按它改写或解释我接下来给的文稿。\n"
            + body
        ).encode(),
        manifest["portable"]["codexMarketplace"]: as_json(catalog),
        plugin_root + ".codex-plugin/plugin.json": as_json({
            **identity, "skills": "./skills/", "interface": {"displayName": label},
        }),
        plugin_root + entry: skill_text,
        plugin_root + "LICENSE": license_text,
        manifest["portable"]["doubao"]: doubao.getvalue(),
        "adapters/triza-plain-language-skill.zip": skill_archive.getvalue(),
    }


def build(destination):
    root = Path(__file__).resolve().parents[1]
    manifest = json.loads((root / "plugin.json").read_text(encoding="utf-8"))
    version = (root / "VERSION").read_text().strip()
    if version != manifest["version"]:
        raise ValueError("Version mismatch")
    roots = {"VERSION", "README.md", "LICENSE", "INSTALL.md", "plugin.json", "skill-catalog.json",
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
    contents = {}
    for name in names:
        source = root / PurePosixPath(name)
        if source.is_symlink():
            raise ValueError(f"Unsupported release symlink: {name}")
        contents[name] = source.read_bytes()
    if "portable" in manifest:
        contents.update(adapters(manifest, contents[manifest["portable"]["entry"]], contents["LICENSE"]))
    contents["skill-catalog.json"] = as_json({"plugin": manifest["name"], "skills": skills})
    checks = []
    with ZipFile(staged, "w", compression=ZIP_DEFLATED, compresslevel=9) as archive:
        for name, content in sorted(contents.items()):
            archive.writestr(name, content)
            checks.append(f"{sha256(content).hexdigest()}  {name}\n")
        archive.writestr("SHA256SUMS", "".join(checks))
    with ZipFile(staged) as archive:
        if archive.testzip() is not None:
            raise ValueError("ZIP CRC failed")
    staged.replace(destination)
    print(f"{version} | {len(contents)} files | {destination}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("output", type=Path)
    build(parser.parse_args().output)
