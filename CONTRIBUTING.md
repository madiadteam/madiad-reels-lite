# How to send a change

Thank you for helping. You do not need perfect English: short, plain sentences are fine. The kit's code
and guides use Vietnamese names and text; you can send changes in English.

## Steps

1. Fork this repository on GitHub.
2. In your fork, make a new branch.
3. Make your change. Keep **one topic per pull request**: a small change is read faster.
4. Run the checks (you need Python 3 and ffmpeg):
   `python3 -m unittest discover -s tests` and `python3 tools/quet-dau-vet.py`.
5. Open a pull request to `main` and fill in the form.

## Finding something to work on

Look at the open issues, or bring your own idea. An issue with the label `set aside for interns` is kept for
the interns of MADIAD's program: you are welcome to comment there, but please do not start on it.

## What gets checked

- **check**: the tests, and a scan for things that must not be published (machine paths, keys, email
  addresses, phone numbers, prices, hidden file information in pictures, sound and video).
- **security-check**: it lists changes that need a careful read, for example workflow files, package
  files, instructions for AI assistants (`AGENTS.md`, `skills/`), binary files, hidden characters, text that looks like a key, and new code that starts programs,
  runs text as code or opens a network address. A finding does not mean you did something wrong. It means
  a maintainer reads that part and decides.

On every pull request from outside, `security-check` starts at once. `check` starts after a maintainer
allows it to run.

## Who can merge

Nothing is merged without a review by MADIAD. Only MADIAD can merge and publish releases: nobody outside
MADIAD gets those rights.

## Rules for what you send

- **AI tools are allowed.** Say in the pull request which tool you used and for what. You are still
  responsible for every line: read it and test it.
- **Send only work you made yourself or are allowed to share.** If something comes from somewhere else,
  name the source and its licence.
- **Never include keys, passwords, tokens or real personal data**, also not in tests, examples,
  screenshots, video, sound or commit messages.
- **Licence:** what you send is published under the licences of this repository. Code is under
  [MIT](LICENSE). Music, sound effects and sample clips are CC0 1.0. Fonts are under the SIL Open Font
  License 1.1. See the end of [README.md](README.md).

## Security problems

Do not open a public issue or pull request for a security problem. Report it privately, as described in
[SECURITY.md](SECURITY.md).

## No promises

Sending a change does not promise payment, a job, a date or a time for an answer. We may ask for changes,
or decide not to merge.
