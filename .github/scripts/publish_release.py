"""Create release assets from the tagged distribution package and publish them."""
import gzip
import hashlib
import json
import os
from pathlib import Path
import plistlib
import re
import subprocess
import tarfile
import tempfile


def binary_paths(targets):
    xcframework = Path("ios/Frameworks/TechPieEcardAuth.xcframework")
    apple = {}
    for entry in plistlib.loads((xcframework / "Info.plist").read_bytes())["AvailableLibraries"]:
        suffix = "-sim" if entry.get("SupportedPlatformVariant") == "simulator" else ""
        apple[entry["SupportedPlatform"] + suffix] = xcframework / entry["LibraryIdentifier"] / entry["LibraryPath"]
    for target in targets:
        if target in apple:
            binary = apple[target]
        else:
            family, arch = target.split("-", 1)
            if family == "android":
                binary = Path("android/src/main/jniLibs") / arch / "libtechpie_ecard_auth.so"
            elif family == "ohos":
                binary = Path("ohos/libs") / arch / "libtechpie_ecard_auth.so"
            elif family in {"windows", "linux"}:
                name = "techpie_ecard_auth.dll" if family == "windows" else "libtechpie_ecard_auth.so"
                binary = Path("binaries") / target / name
            else:
                raise ValueError(f"Unknown release target: {target}")
        if not binary.exists():
            raise ValueError(f"Missing native artifact: {binary}")
        yield target, binary


def normalized(member):
    member.uid = member.gid = member.mtime = 0
    member.uname = member.gname = ""
    return member


def assets(tag, metadata, out):
    manifest = Path("SHA256SUMS")
    subprocess.run(["sha256sum", "--strict", "--check", "--quiet", str(manifest)], check=True)
    files = [line.split("  ", 1)[1] for line in manifest.read_text().splitlines()] + [str(manifest)]
    # The checksum file covers regular files. Git also preserves the framework
    # symlinks necessary to use macOS slices.
    entries = subprocess.check_output(["git", "ls-files", "--stage", "-z"], text=True).split("\0")
    files += [entry.split("\t", 1)[1] for entry in entries if entry.startswith("120000 ")]
    if any(Path(name).is_absolute() or {"..", ".git", ".github"} & set(Path(name).parts)
           or Path(name).suffix.lower() in {".c", ".cc", ".cpp", ".cxx", ".hpp", ".hxx", ".m", ".mm"}
           for name in files):
        raise ValueError("Unexpected source or CI file in package")

    package = out / f"techpie_native_plugin-{tag.removeprefix('v')}.tar.gz"
    subprocess.run(["git", "archive", "--format=tar.gz", "--prefix=techpie_native_plugin/",
                    "-o", str(package), "HEAD", "--", *files], check=True)
    paths = [package, manifest]
    for target, binary in binary_paths(metadata["targets"]):
        archive = out / f"{target}.tar.gz"
        with archive.open("wb") as dest, gzip.GzipFile(filename="", mode="wb", fileobj=dest, mtime=0) as zipped:
            with tarfile.open(fileobj=zipped, mode="w") as tar:
                tar.add(binary, arcname=binary.name, filter=normalized)
                tar.add("licenses", arcname="licenses", filter=normalized)
        paths.append(archive)
    return paths


def tag_metadata(repo, tag):
    if not re.fullmatch(r"v?(?:0|[1-9]\d*)\.(?:0|[1-9]\d*)\.(?:0|[1-9]\d*)(?:-rc\.[1-9]\d*)?", tag):
        raise ValueError("Run this workflow on a published version tag")
    # Actions can check the event out at its peeled commit. Read the original
    # annotated tag from GitHub and verify it names the package being archived.
    ref = json.loads(subprocess.check_output(["gh", "api", f"repos/{repo}/git/ref/tags/{tag}"], text=True))["object"]
    if ref["type"] != "tag":
        raise ValueError("Expected an annotated distribution tag")
    annotation = json.loads(subprocess.check_output(["gh", "api", f"repos/{repo}/git/tags/{ref['sha']}"], text=True))
    if annotation["tag"] != tag or annotation["object"]["type"] != "commit":
        raise ValueError("Invalid binary release tag")
    return json.loads(annotation["message"]), annotation["object"]["sha"]


def main():
    tag = os.environ["RELEASE_TAG"]
    repo = os.environ["GITHUB_REPOSITORY"]
    metadata, commit = tag_metadata(repo, tag)
    if os.environ["GITHUB_EVENT_NAME"] == "push":
        head = subprocess.check_output(["git", "rev-parse", "HEAD"], text=True).strip()
        if commit != head:
            raise ValueError("The remote tag changed after the push")
    subprocess.run(["git", "switch", "--quiet", "--detach", commit], check=True)
    with tempfile.TemporaryDirectory() as work:
        out = Path(work)
        files = assets(tag, metadata, out)
        gh = ["gh", "release"]
        lookup = subprocess.run([*gh, "view", tag, "-R", repo, "--json", "isDraft,assets"],
                                capture_output=True, text=True)
        if lookup.returncode:
            if "release not found" not in lookup.stderr.lower() and "404" not in lookup.stderr:
                raise RuntimeError(lookup.stderr)
            notes = out / "release-notes.md"
            notes.write_text(metadata["notes"], encoding="utf-8")
            subprocess.run([*gh, "create", tag, "-R", repo, "--verify-tag", "--draft",
                            "--title", metadata["title"], "--notes-file", str(notes)], check=True)
            current, draft = {}, True
        else:
            release = json.loads(lookup.stdout)
            current = {asset["name"]: asset.get("digest") for asset in release["assets"]}
            draft = release["isDraft"]
        missing = []
        for file in files:
            if file.name not in current:
                missing.append(file)
                continue
            with file.open("rb") as src:
                if current[file.name] != "sha256:" + hashlib.file_digest(src, "sha256").hexdigest():
                    raise ValueError(f"Existing release asset differs: {file.name}")
        if missing:
            if not draft:
                raise ValueError("Published release is missing expected assets")
            subprocess.run([*gh, "upload", tag, "-R", repo, *missing], check=True)
        if draft:
            prerelease = str(metadata["prerelease"]).lower()
            subprocess.run([*gh, "edit", tag, "-R", repo, "--draft=false", f"--prerelease={prerelease}"], check=True)


if __name__ == "__main__":
    main()
