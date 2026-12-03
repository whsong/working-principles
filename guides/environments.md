# Guide: Environments

**Applies to:** work that may run on Windows, WSL, Linux over SSH, or a cloud sandbox.

**Last checked:** 2026-11-15.

## Everywhere

- Quote paths. Paths may contain spaces and non-ASCII characters.
- State the text encoding explicitly when reading and writing files; use UTF-8 without a byte-order mark.

## Windows

- Two shells are common: PowerShell and Git Bash. Their syntax differs (quoting, environment variables, path separators, `/dev/null`). Write project scripts in a cross-platform language such as Python when they must run everywhere.
- Windows PowerShell 5 writes UTF-16 or adds a byte-order mark by default. PowerShell 7 writes UTF-8 without one.
- Git may convert line endings on checkout; the repository's `.gitattributes` settles it (see the git guide).
- Creating symlinks needs Developer Mode or administrator rights.
- Very long paths can fail; keep repositories near the drive root or the user directory.

## File-sync folders

Folders kept in step by a sync service such as OneDrive, Google Drive or Dropbox.

### Any sync service

- Keep the repository outside the synced folder. A sync service uploads files one at a time, while git relies on several files under `.git` changing together, so an interrupted or two-sided sync can corrupt the repository. Dependency folders such as `node_modules` hold tens of thousands of files that each machine should install for itself.
- A synced folder is not updated atomically. Another device can see some files new and others old, and two devices that change the same file produce a conflict copy.
- To read a repository's files on other devices, give the synced folder a read-only view of them and let one machine do all the writing. The repository stays the only original (handbook, chapter 3).

### OneDrive on Windows

Found by trial on 2026-12-01 with the OneDrive sync client on Windows 11; Microsoft does not document or support this, so repeat the trial after a client update.

- OneDrive follows a directory junction placed inside its folder and uploads what the junction points to. A junction is therefore no way to keep a folder such as `node_modules` out of the upload.
- The same behaviour gives the read-only view: a folder inside OneDrive that holds junctions to chosen folders of a repository kept elsewhere, for example `docs` and `src`, and none to `.git` or to dependency folders.
- OneDrive does not notice a change made through the original path until it scans again. In the trial nothing was uploaded for several minutes; after sync was paused and resumed, the change was uploaded more than ten minutes later. The view lags, so do not rely on it being current.
- A junction can point only to a folder. A file symbolic link does not extend the view to single files: OneDrive uploads it as an empty file, so other devices see the name with size 0 and no content (tried 2026-12-02). On the machine that holds the repository the link still opens the real file, so it helps local reading only. Creating one needs Developer Mode or administrator rights.
- OneDrive marks the junction read-only, and removing it then fails with "Access is denied". Clear the flag on the link itself (`attrib -R <junction> /L`), then remove the link with `rmdir`, which leaves the folder it points to untouched. Never delete a junction with a recursive delete.

## WSL

- Keep repositories inside the Linux file system (under the home directory), not under `/mnt/c`. Access across the boundary is slow and file permissions and line endings behave differently.
- A WSL distribution has its own tools, configuration and credentials, separate from Windows.

## Linux over SSH

- Run long jobs detached (`tmux`, or `nohup`) with output written to a log file, so a dropped connection does not kill them.
- Do not assume administrator rights. Install into the user directory or a project environment.
- A shared machine has other users: check free disk, memory and processors or GPUs before starting heavy work, and do not leave secrets in shared locations.

## Cloud sandbox

- Only the repository is present. No home-directory configuration, no local clones, no credentials beyond what the platform injects.
- Network access may be restricted, so fetching a URL can fail.
- The machine is temporary. Anything not committed and pushed is lost.
