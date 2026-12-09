# Public release checks, 2026-12-09

The entire idea and project-specific design were 100% AI-generated.
This device has not been tested on real hardware or physically fit-tested.

These checks cover the new IR360 directory and the new parent README paragraph.
They do not audit older SmartHomeDIY projects or repository history.

- Gitleaks 8.30.1 reported no detected secrets in the release directory, including nested archives.
- Additional checks found no personal home-directory paths or private-key headers in published files or native CAD archives.
- Private AI skills, dependencies, local configuration and compiled firmware were excluded.
- Python and FreeCAD macro syntax, JSON readability and the new documentation links were checked.
- Native FreeCAD archives passed ZIP integrity checks.
- The final source ZIP has a SHA-256 manifest; every bundled file was checked against it.
- Original PCB and native CAD file hashes were preserved during release preparation.

The October digital engineering evidence is retained as historical evidence. It was not rerun
as a new hardware validation in December. Privacy scans detect known patterns; they are not a
guarantee against every possible undiscovered secret. Inspect future changes before publishing.

Run `python3 scripts/package_release.py` to rebuild the ZIP and its manifest in `release/`.
The generated archive is ignored by Git. Scan it before uploading as a public release asset.
