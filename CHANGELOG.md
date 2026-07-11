# Changelog

All notable changes to this project are documented here.
Format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/);
this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

## [0.1.0] - 2026-07-11

### Added
- Initial standalone release, extracted and sanitized from internal CHART ROOM pipeline.
- Nodes+edges JSON → linked Obsidian `.md` vault with `[[wikilinks]]`.
- `_GraphIndex.md` MOC grouped by community.
- `--dedup` flag to merge duplicate nodes by `norm_label`.
- Collision-safe filenames (strips illegal chars, truncates at 100, auto-renames collisions).
