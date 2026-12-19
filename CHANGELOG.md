# Changelog

All notable changes to this project are listed here, newest first.
The format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/).

## [Unreleased]

### Fixed
- If another program was running at the `--host` address, `read` ended in a Python error.
- `score --only` with a mistyped case name ran nothing and still said it had written the scoreboard.
- `prompt -o` and `questions -o` stopped when the folder did not exist yet. They now make it, as `read` and `build` do.
- `read` could spend minutes on a reading and then lose it because the file could not be saved. It now checks first.
- When an author put a heading inside an answer, everything after it was dropped without a word.
- `build --seed` with a file that is not a Visio drawing ended in a Python error.
- A backslash in the process title crashed `build`.
- Text copied from Word can hold hidden characters. They made a Visio file that would not open and crashed the Excel table. They are now written as spaces.
- A step name with a comma in it became two steps in the Excel table, so the arrow led nowhere.
- A step whose words start with "=" was written to the Excel table as a formula.
- A label such as "Amount <50?" could lose its text in the quick picture, because "<" was read as the start of web page code.
- In the quick picture, steps named "a-b" and "a b" became one box, and a step named the same as its lane broke the picture.
- A step quoting "approved" passed the source check when the text only said "unapproved". A quote must now be whole words from the text.
- `--host localhost:11434` ended in a Python error, because `http://` was missing. It is now filled in.
- Giving it a Word document or a folder ended in a Python error. It now says the file is not plain text and what to do.
- An empty text file was sent to the model, which then had to make up a process. It is now refused.
- `check` and `build` ignored `--answers` when `--source` was not given too, so nothing was checked against the answers. They now say what is missing.
- `read --repairs -1` crashed, and `score --runs 0` scored nothing. Numbers that make no sense are now refused.

### Added
- A readable page report, with tests for its questions, sources, checks and table escaping.

## [0.1.0] - 2026-10-03

First version. You write a process down in plain text and get a Visio flow chart, with the sentence behind every box.

- Reading the process with a local model, and asking the author to close any gaps.
- A scoreboard that marks a model's readings against eleven reference processes, with a first run of two local models and later runs of three stronger models.
- Every generated Visio file is opened by a second program on each push, including Microsoft's free Visio Viewer, so a broken file fails the build.
- Readings that were right are no longer refused.
