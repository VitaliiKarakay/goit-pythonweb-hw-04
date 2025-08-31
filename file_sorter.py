import argparse
import asyncio
import logging
import os
from pathlib import Path

import aiofiles
import aiofiles.os
import aiofiles.ospath
import shutil


logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    handlers=[logging.StreamHandler()]
)


async def copy_file(file_path: Path, output_dir: Path):
    try:
        ext = file_path.suffix.lower().lstrip(".") or "no_extension"
        target_folder = output_dir / ext
        await aiofiles.os.makedirs(target_folder, exist_ok=True)

        target_path = target_folder / file_path.name

        loop = asyncio.get_running_loop()
        await loop.run_in_executor(None, shutil.copy2, file_path, target_path)

        logging.info(f"Copied: {file_path} -> {target_path}")
    except Exception as e:
        logging.error(f"Error copying {file_path}: {e}")


async def read_folder(source_dir: Path, output_dir: Path):
    tasks = []
    for root, _, files in os.walk(source_dir):
        for file in files:
            file_path = Path(root) / file
            tasks.append(copy_file(file_path, output_dir))

    await asyncio.gather(*tasks)


async def main():
    parser = argparse.ArgumentParser(description="Async file sorter by extension")
    parser.add_argument("source", type=str, help="Source folder with files")
    parser.add_argument("output", type=str, help="Destination folder for sorted files")

    args = parser.parse_args()

    source_dir = Path(args.source)
    output_dir = Path(args.output)

    if not source_dir.exists() or not source_dir.is_dir():
        logging.error(f"Source folder does not exist: {source_dir}")
        return

    await read_folder(source_dir, output_dir)


if __name__ == "__main__":
    asyncio.run(main())
