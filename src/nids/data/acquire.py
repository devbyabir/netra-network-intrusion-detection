"""Download, verify and extract the dataset.

Run with: python -m nids.data.acquire

An archive is treated as untrusted until it has passed every check. Size is checked
first, then SHA-256, then each file's CRC-32, and only then is anything extracted.
"""

import sys
import time
import urllib.error
import urllib.request
import zipfile
from pathlib import Path

from nids.config import Config, DatasetConfig, load_config
from nids.reproducibility import file_sha256

CHUNK_BYTES = 1024 * 1024
MAX_ATTEMPTS = 6
RETRY_DELAY_SECONDS = 5
TIMEOUT_SECONDS = 60
USER_AGENT = "nids-dataset-download"


class DatasetIntegrityError(RuntimeError):
    """Raised when a dataset file fails verification."""


def _fetch_into(url: str, part_path: Path, expected_size: int) -> None:
    """Append the missing bytes of a download to the partial file."""
    start = part_path.stat().st_size if part_path.exists() else 0
    headers = {"User-Agent": USER_AGENT}
    if start:
        headers["Range"] = f"bytes={start}-"

    request = urllib.request.Request(url, headers=headers)
    with urllib.request.urlopen(request, timeout=TIMEOUT_SECONDS) as response:
        # A server that ignores Range sends the whole file; appending it would corrupt ours.
        mode = "ab" if start and response.status == 206 else "wb"
        with part_path.open(mode) as file:
            while chunk := response.read(CHUNK_BYTES):
                file.write(chunk)

    if part_path.stat().st_size < expected_size:
        raise ConnectionError("Connection ended before the full file arrived.")


def download_file(
    url: str, destination: Path, expected_size: int, retry_delay: float = RETRY_DELAY_SECONDS
) -> None:
    """Download to a `.part` file, resuming after failures, then rename it into place.

    The dataset host has dropped connections intermittently, so resuming matters. The
    final name only appears after the whole file arrives, so a partial file can never
    be mistaken for a complete one.
    """
    destination.parent.mkdir(parents=True, exist_ok=True)
    part_path = destination.with_name(destination.name + ".part")

    for attempt in range(1, MAX_ATTEMPTS + 1):
        try:
            _fetch_into(url, part_path, expected_size)
            break
        except (OSError, urllib.error.URLError) as error:
            print(f"Attempt {attempt}/{MAX_ATTEMPTS} failed: {error}")
            if attempt == MAX_ATTEMPTS:
                raise
            time.sleep(retry_delay)

    actual_size = part_path.stat().st_size
    if actual_size != expected_size:
        part_path.unlink()
        raise DatasetIntegrityError(f"Expected {expected_size} bytes, got {actual_size}.")
    part_path.replace(destination)


def verify_archive(path: Path, dataset: DatasetConfig) -> str:
    """Check size and SHA-256, returning the SHA-256 that was computed."""
    actual_size = path.stat().st_size
    if actual_size != dataset.size_bytes:
        raise DatasetIntegrityError(f"Expected {dataset.size_bytes} bytes, got {actual_size}.")

    actual_sha256 = file_sha256(path)
    if dataset.sha256 and actual_sha256 != dataset.sha256:
        raise DatasetIntegrityError(
            f"SHA-256 mismatch: expected {dataset.sha256}, got {actual_sha256}."
        )
    return actual_sha256


def verify_members(path: Path, members: dict[str, str]) -> None:
    """Check the zip holds exactly the expected files, with the expected CRC-32 values."""
    with zipfile.ZipFile(path) as archive:
        found = {info.filename: f"{info.CRC:08x}" for info in archive.infolist()}
        if found != members:
            raise DatasetIntegrityError(f"Unexpected archive contents: {found}")
        corrupted = archive.testzip()  # Reads every file and recomputes its CRC-32.
        if corrupted is not None:
            raise DatasetIntegrityError(f"Corrupted file in archive: {corrupted}")


def extract_members(path: Path, destination: Path, members: dict[str, str]) -> None:
    """Extract only the verified files, by name, directly into one folder.

    Names come from the config rather than the archive, and each is flattened to its
    base name, so a crafted name such as `../../x` cannot write outside the folder.
    """
    destination.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(path) as archive:
        for name in members:
            if Path(name).name != name:
                raise DatasetIntegrityError(f"Unsafe file name in dataset config: {name!r}")
            with archive.open(name) as source, (destination / name).open("wb") as target:
                while chunk := source.read(CHUNK_BYTES):
                    target.write(chunk)


def acquire(config: Config) -> str:
    """Make sure a verified, extracted dataset exists. Returns the archive's SHA-256."""
    dataset = config.dataset
    archive_path = config.paths.data_raw / dataset.archive_name

    if archive_path.exists():
        print(f"Archive already present: {dataset.archive_name}")
    else:
        print(f"Downloading {dataset.archive_name} ({dataset.size_bytes} bytes)")
        download_file(dataset.url, archive_path, dataset.size_bytes)

    sha256 = verify_archive(archive_path, dataset)
    verify_members(archive_path, dataset.members)
    extract_members(archive_path, config.paths.data_raw / dataset.extract_dir, dataset.members)
    return sha256


def main() -> int:
    config = load_config()
    try:
        sha256 = acquire(config)
    except (DatasetIntegrityError, OSError, zipfile.BadZipFile) as error:
        print(f"[FAIL] {error}")
        return 1

    print(f"[PASS] size, member list and CRC-32 verified. SHA-256: {sha256}")
    if config.dataset.sha256:
        print("[PASS] SHA-256 matches the pinned value.")
    else:
        print("[WARN] No SHA-256 is pinned. Add the value above to configs/default.toml.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
