import argparse
import asyncio
import logging
from pathlib import Path
from shutil import copy2
from typing import List


logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s",
)
logger = logging.getLogger(__name__)


def parse_arguments() -> argparse.Namespace:
    """Parse command line arguments for source and destination folders."""
    parser = argparse.ArgumentParser(
        description="Asynchronously sort files from a source folder into extension-based subfolders."
    )
    parser.add_argument(
        "source",
        type=Path,
        help="Path to the source folder containing files to sort.",
    )
    parser.add_argument(
        "destination",
        type=Path,
        help="Path to the destination folder where files will be copied.",
    )
    return parser.parse_args()


def make_unique_path(target_path: Path) -> Path:
    """Return a unique path if the destination file already exists."""
    counter = 1
    new_path = target_path
    while new_path.exists():
        new_name = f"{target_path.stem}_{counter}{target_path.suffix}"
        new_path = target_path.with_name(new_name)
        counter += 1
    return new_path


async def copy_file(source_file: Path, destination_root: Path) -> None:
    """Copy a single file into the destination subfolder based on its extension."""
    extension = source_file.suffix.lower().lstrip('.') or "no_extension"
    target_folder = destination_root / extension
    try:
        await asyncio.to_thread(target_folder.mkdir, parents=True, exist_ok=True)
        target_path = target_folder / source_file.name
        if await asyncio.to_thread(target_path.exists):
            target_path = await asyncio.to_thread(make_unique_path, target_path)
        await asyncio.to_thread(copy2, source_file, target_path)
        logger.info("Copied %s -> %s", source_file, target_path)
    except Exception as error:
        logger.exception("Failed to copy %s: %s", source_file, error)


async def read_folder(source: Path, destination: Path) -> None:
    """Recursively read all files in the source folder and copy them asynchronously."""
    if not await asyncio.to_thread(source.exists):
        logger.error("Source folder does not exist: %s", source)
        return

    if not await asyncio.to_thread(source.is_dir):
        logger.error("Source path is not a folder: %s", source)
        return

    try:
        all_paths = await asyncio.to_thread(lambda: list(source.rglob("*")))
    except Exception as error:
        logger.exception("Failed to scan source folder %s: %s", source, error)
        return

    file_tasks: List[asyncio.Task] = []
    for path in all_paths:
        if path.is_file():
            file_tasks.append(asyncio.create_task(copy_file(path, destination)))

    if not file_tasks:
        logger.info("No files found in source folder: %s", source)
        return

    await asyncio.gather(*file_tasks)


def main() -> None:
    """Main entry point for the script."""
    args = parse_arguments()
    source_folder = args.source.resolve()
    destination_folder = args.destination.resolve()
    logger.info("Sorting files from %s to %s", source_folder, destination_folder)
    asyncio.run(read_folder(source_folder, destination_folder))


if __name__ == "__main__":
    main()