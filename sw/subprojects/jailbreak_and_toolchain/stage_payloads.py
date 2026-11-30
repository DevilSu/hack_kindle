#!/usr/bin/env python3
"""Stage and verify Step 1.1 Kindle PW3 jailbreak & toolchain payloads."""

from __future__ import annotations

import argparse
import getpass
import hashlib
import json
import os
import shutil
import stat
import sys
import tarfile
import zipfile
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[3]
PROFILE_PATH = REPO_ROOT / "hw" / "common" / "pw3_hardware_profile.json"
MANIFEST_PATH = (
    REPO_ROOT / "backups" / "pw3_stock_5.13.7_2026-11-29" / "BACKUP_MANIFEST.json"
)
DOWNLOADS_DIR = REPO_ROOT / "downloads"
EXTRACTED_DIR = DOWNLOADS_DIR / "extracted"

USBNET_ARCHIVE = "kindle-usbnet-0.22.N-r19297.tar.xz"
USBNET_EXPECTED_SHA256 = (
    "cf971557d42cc0a6d7699f1c743108c681fa41e3d67ee5802a91932d130d4032"
)
USBNET_INSTALLER_NAME = "Update_usbnet_0.22.N_install_pw2_and_up.bin"

REQUIRED_ARCHIVES = (
    "WinterBreak.tar.gz",
    "PEKI.zip",
    "kual-mrinstaller-1.7.N-r19303.zip",
    USBNET_ARCHIVE,
    "renameotabin.zip",
)

EXPECTED_STAGED_RELPATHS = (
    ".active_content_sandbox/store/resource/cachedResources/index.html",
    ".active_content_sandbox/store/resource/cachedResources/secondaryStore.html",
    "mesquito/index.html",
    "mesquito/sdk.js",
    "apps/tech.hackerdude.winterbreak/index.html",
    "apps/tech.hackerdude.winterbreak/dialoger.html",
    "documents/KUAL.sh",
    "documents/KUAL.jar",
    "extensions/MRInstaller/bin/mrinstaller.sh",
    "extensions/MRInstaller/menu.json",
    "extensions/renameotabin/config.xml",
    "extensions/renameotabin/menu.json",
    f"mrpackages/{USBNET_INSTALLER_NAME}",
    "extensions/fbink/bin/fbink",
)


def default_kindle_mount() -> Path:
    """Resolve the default Kindle mount directory for the active OS user."""
    env_override = os.environ.get("KINDLE_MOUNT")
    if env_override:
        return Path(env_override)
    return Path("/media") / getpass.getuser() / "Kindle"


def sha256_file(path: Path) -> str:
    """Compute hex SHA-256 digest of a file."""
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        while chunk := handle.read(1024 * 1024):
            digest.update(chunk)
    return digest.hexdigest()


def copy_file_fat_safe(src: Path, dst: Path) -> None:
    """Copy a file and preserve mtime without failing on vfat chmod semantics."""
    dst.parent.mkdir(parents=True, exist_ok=True)
    st = src.stat()
    shutil.copyfile(src, dst)
    os.utime(dst, (st.st_atime, st.st_mtime))


def copy_tree_fat_safe(src_root: Path, dst_root: Path) -> int:
    """Recursively mirror a directory tree onto FAT32, including dotfiles."""
    copied = 0
    for root, dirs, files in os.walk(src_root):
        rel = Path(root).relative_to(src_root)
        target_dir = dst_root / rel
        target_dir.mkdir(parents=True, exist_ok=True)
        for dirname in dirs:
            (target_dir / dirname).mkdir(parents=True, exist_ok=True)
        for fname in files:
            copy_file_fat_safe(Path(root) / fname, target_dir / fname)
            copied += 1
    return copied


def check_prerequisites(kindle_mount: Path) -> dict:
    """Verify stock backup manifest integrity, Kindle mount, and firmware version."""
    if not PROFILE_PATH.is_file():
        raise FileNotFoundError(f"Missing hardware profile: {PROFILE_PATH}")
    profile = json.loads(PROFILE_PATH.read_text(encoding="utf-8"))
    expected_fw = profile["device"]["expected_firmware_prefix"]

    if not MANIFEST_PATH.is_file():
        raise FileNotFoundError(f"Missing backup manifest: {MANIFEST_PATH}")
    manifest = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))
    if manifest.get("sha256_mismatches") != 0 or manifest.get("missing_files") != 0:
        raise RuntimeError("Backup manifest indicates incomplete or mismatched backup")

    version_file = kindle_mount / "system" / "version.txt"
    if not version_file.is_file():
        raise FileNotFoundError("Kindle is not mounted or system/version.txt missing")
    version_text = version_file.read_text(encoding="utf-8").strip()
    if not version_text.startswith(expected_fw):
        raise RuntimeError(
            f"Unexpected firmware {version_text!r}; expected prefix {expected_fw!r}"
        )

    for archive in REQUIRED_ARCHIVES:
        archive_path = DOWNLOADS_DIR / archive
        if not archive_path.is_file():
            raise FileNotFoundError(f"Missing downloaded archive: {archive}")

    usbnet_sha = sha256_file(DOWNLOADS_DIR / USBNET_ARCHIVE)
    if usbnet_sha != USBNET_EXPECTED_SHA256:
        raise RuntimeError(
            f"{USBNET_ARCHIVE} SHA-256 mismatch: {usbnet_sha} != {USBNET_EXPECTED_SHA256}"
        )

    return {"manifest": manifest, "firmware": version_text}


def purge_root_ota_files(kindle_mount: Path, manifest: dict) -> list[str]:
    """Delete partial/stray OTA files on Kindle root after confirming backup parity."""
    sample_hashes = {
        entry["path"]: entry["sha256"]
        for entry in manifest.get("verified_sha256_samples", [])
    }
    purged: list[str] = []

    partial = kindle_mount / "update.bin.tmp.partial"
    if partial.exists():
        expected_hash = sample_hashes.get("update.bin.tmp.partial")
        if expected_hash and sha256_file(partial) != expected_hash:
            raise RuntimeError(
                "update.bin.tmp.partial SHA-256 differs from backup manifest; aborting delete"
            )
        partial.unlink()
        purged.append("update.bin.tmp.partial")

    for entry in sorted(kindle_mount.iterdir()):
        if not entry.is_file():
            continue
        name = entry.name
        if name.endswith(".bin") or name.endswith(".tmp.partial") or name.endswith(".bin.tmp"):
            entry.unlink()
            purged.append(name)

    return purged


def extract_archives() -> dict[str, Path]:
    """Extract all required staging archives into gitignored downloads/extracted."""
    if EXTRACTED_DIR.exists():
        shutil.rmtree(EXTRACTED_DIR)
    EXTRACTED_DIR.mkdir(parents=True, exist_ok=True)

    targets: dict[str, Path] = {}

    def unpack_tar(name: str, mode: str) -> Path:
        out = EXTRACTED_DIR / name.split(".")[0]
        out.mkdir(parents=True, exist_ok=True)
        with tarfile.open(DOWNLOADS_DIR / name, mode) as tf:
            tf.extractall(out, filter="data")
        return out

    def unpack_zip(name: str) -> Path:
        out = EXTRACTED_DIR / name.rsplit(".", 1)[0]
        out.mkdir(parents=True, exist_ok=True)
        with zipfile.ZipFile(DOWNLOADS_DIR / name, "r") as zf:
            zf.extractall(out)
        return out

    targets["winterbreak"] = unpack_tar("WinterBreak.tar.gz", "r:gz")
    targets["peki"] = unpack_zip("PEKI.zip")
    targets["mrpi"] = unpack_zip("kual-mrinstaller-1.7.N-r19303.zip")
    targets["usbnet"] = unpack_tar(USBNET_ARCHIVE, "r:xz")
    targets["renameotabin"] = unpack_zip("renameotabin.zip")
    return targets


def stage_all(kindle_mount: Path) -> dict:
    """Purge OTA blobs, clear stale Store LocalStorage, and stage all Step 1.1 payloads."""
    pre = check_prerequisites(kindle_mount)
    purged = purge_root_ota_files(kindle_mount, pre["manifest"])
    extracted = extract_archives()

    local_storage = (
        kindle_mount / ".active_content_sandbox" / "store" / "resource" / "LocalStorage"
    )
    cleared_localstorage: list[str] = []
    if local_storage.is_dir():
        for item in sorted(local_storage.iterdir()):
            if item.is_file():
                cleared_localstorage.append(item.name)
                item.unlink()
            elif item.is_dir():
                cleared_localstorage.append(item.name)
                shutil.rmtree(item)

    wb_files = copy_tree_fat_safe(extracted["winterbreak"], kindle_mount)

    for fname in ("KUAL.sh", "KUAL.jar"):
        copy_file_fat_safe(
            extracted["peki"] / fname, kindle_mount / "documents" / fname
        )

    copy_tree_fat_safe(
        extracted["mrpi"] / "extensions" / "MRInstaller",
        kindle_mount / "extensions" / "MRInstaller",
    )
    (kindle_mount / "mrpackages").mkdir(parents=True, exist_ok=True)

    copy_file_fat_safe(
        extracted["usbnet"] / "USBNetwork" / USBNET_INSTALLER_NAME,
        kindle_mount / "mrpackages" / USBNET_INSTALLER_NAME,
    )

    rename_src = extracted["renameotabin"] / "renameotabin"
    if (rename_src / "renameotabin" / "menu.json").is_file():
        rename_src = rename_src / "renameotabin"
    copy_tree_fat_safe(rename_src, kindle_mount / "extensions" / "renameotabin")

    fbink_src = extracted["usbnet"] / "USBNetwork" / "src" / "usbnet" / "bin" / "fbink"
    copy_file_fat_safe(
        fbink_src, kindle_mount / "extensions" / "fbink" / "bin" / "fbink"
    )

    os.sync()

    return {
        "purged_root_ota": purged,
        "cleared_localstorage": cleared_localstorage,
        "winterbreak_files_copied": wb_files,
    }


def verify_staged(kindle_mount: Path) -> dict:
    """Assert zero root OTA files and complete staged Step 1.1 payload presence."""
    pre = check_prerequisites(kindle_mount)

    root_ota_leftovers = [
        entry.name
        for entry in sorted(kindle_mount.iterdir())
        if entry.is_file()
        and (
            entry.name.endswith(".bin")
            or entry.name.endswith(".tmp.partial")
            or entry.name.endswith(".bin.tmp")
        )
    ]
    if root_ota_leftovers:
        raise AssertionError(f"Root OTA/bin files still present: {root_ota_leftovers}")

    local_storage = (
        kindle_mount / ".active_content_sandbox" / "store" / "resource" / "LocalStorage"
    )
    stale_ls = (
        [p.name for p in local_storage.iterdir()] if local_storage.is_dir() else []
    )
    if stale_ls:
        raise AssertionError(f"Stale LocalStorage entries remain: {stale_ls}")

    verified_files: dict[str, int] = {}
    for rel in EXPECTED_STAGED_RELPATHS:
        target = kindle_mount / rel
        if not target.is_file():
            raise AssertionError(f"Missing staged payload: $KINDLE_MNT/{rel}")
        size = target.stat().st_size
        if size <= 0:
            raise AssertionError(f"Zero-byte staged payload: $KINDLE_MNT/{rel}")
        verified_files[f"$KINDLE_MNT/{rel}"] = size

    stat_vfs = os.statvfs(kindle_mount)
    free_bytes = stat_vfs.f_bavail * stat_vfs.f_frsize

    return {
        "status": "VERIFIED PASS",
        "firmware": pre["firmware"],
        "backup_manifest_files": pre["manifest"]["total_files"],
        "root_ota_files_remaining": root_ota_leftovers,
        "stale_localstorage_remaining": stale_ls,
        "free_bytes": free_bytes,
        "free_gib": round(free_bytes / (1024**3), 3),
        "staged_artifacts": verified_files,
    }


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Stage and verify Kindle PW3 Step 1.1 payloads."
    )
    parser.add_argument(
        "--kindle-mount",
        type=Path,
        default=default_kindle_mount(),
        help="Path to mounted Kindle USB root (default: /media/$USER/Kindle)",
    )
    parser.add_argument(
        "--verify-only",
        action="store_true",
        help="Verify staged state without modifying the Kindle drive",
    )
    args = parser.parse_args()

    mode_info = {}
    if not args.verify_only:
        mode_info = stage_all(args.kindle_mount)
    report = verify_staged(args.kindle_mount)
    if mode_info:
        report["staging_actions"] = mode_info

    # Normalize permissions on extracted host scripts if needed without leaking paths
    os.chmod(Path(__file__), os.stat(Path(__file__)).st_mode | stat.S_IXUSR)
    print(json.dumps(report, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
