# Release checklist

1. Update `src/version.txt` and `docs/releases/vX.Y.Z.md` together. Push the reviewed commit to `main`.
2. Wait for **CI** on that commit. Each native runner builds the release binary once, tests it and uploads its archive and SHA-256 file for 30 days. Review the native tests, terminal behavior, font and installer before tagging. Pull request builds are excluded from releases.
3. Push the matching `vX.Y.Z` tag on the tested commit. **Release** runs one Linux job. It downloads the four packages from one successful main CI run for that exact commit, checks the checksums, versions and targets, and creates a draft. It never compiles or falls back to a different commit.
4. Review the draft archives, `SHA256SUMS`, notes and installation instructions. Publish the draft explicitly. Installers using `latest` cannot see drafts.

If CI is pending, wait for completion and rerun the release job. For a failed native job, retry only failed CI jobs. If artifacts expired, rerun all CI jobs for the original commit, then retry Release. A manual CI run on main also works when main still points to the tagged commit. Do not move a published tag.

The workflow verifies that the tag matches the executable version. It packages only allowlisted files; configuration, credentials, caches, and local helper scripts are not included. No real model requests are required by the tests.

Create an archive locally, without publishing:

```sh
python3 tools/package_release.py --binary zig-out/bin/shell-buddy --platform macos --architecture aarch64
```

Use the actual binary target, not necessarily the host target. The packager validates ELF, Mach-O, or PE architecture and writes the archive, per-archive checksum, and consolidated `dist/SHA256SUMS`.

Initial targets: macOS aarch64, macOS x86_64, Linux x86_64 musl, and Windows x86_64. `dist/` is ignored. Binaries are unsigned and macOS builds are not notarized; the release notes must state this.
