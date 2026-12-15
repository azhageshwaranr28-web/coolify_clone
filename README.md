# coolify_clone

## Project status

This checkout currently contains **one Git LFS object**, `coolify_clone.zip` (234,092,568 bytes). It does not contain the application source tree, package manifest, tests, or deployment configuration, so the application itself cannot yet be meaningfully reviewed or run from this checkout. The checked-out ZIP is an LFS pointer until Git LFS downloads the actual archive.

## Get and prepare the project archive

1. Install [Git LFS](https://git-lfs.com/) and `unzip` (Python 3.9+ is needed for the helper below).
2. From the repository root, run:

   ```sh
   git lfs install
   git lfs pull
   python3 scripts/prepare_archive.py --list
   python3 scripts/prepare_archive.py --extract
   ```

   The archive is extracted into `workspace/coolify_clone/`. The helper validates the ZIP and its member paths before extraction, rejects symlinks and path traversal, and will not overwrite an existing destination. To use a different destination, pass `--extract-to PATH`.

3. Inspect the extracted archive's top-level files to identify its actual framework and follow its own setup instructions. This repository intentionally does not guess the archive's stack or fabricate run commands.

If `git lfs pull` cannot fetch the object, verify that the GitHub repository still has the LFS object and that your Git LFS installation is configured. Do not unzip the 134-byte pointer file; it is not the archive.

## Helper checks

Run the archive helper's tests with:

```sh
python3 -m unittest discover -s tests -v
```

## What can be reviewed next

Once the LFS archive is hydrated and unpacked, the source tree can be analyzed for build instructions, functionality, tests, and deployment readiness. Keeping the large binary archive in Git LFS avoids adding another copy of it to the repository history.
