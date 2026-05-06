# goit-pythonweb-hw-04

Asynchronous file sorter script

## Usage

```bash
python async_sort.py <source_folder> <destination_folder>
```

## Description

The script reads all files recursively from the source folder and copies them into subfolders
under the destination folder based on each file's extension. It uses `asyncio` with threads to
perform file operations concurrently and logs errors on failure.