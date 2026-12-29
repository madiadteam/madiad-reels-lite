# Security policy

## Reporting a vulnerability

Report it privately: open the **Security** tab of this repository and choose **Report a vulnerability**,
or write to info (at) madiad.com with `madiad-reels-lite` in the subject. Please include what you found,
how to reproduce it, and what an attacker could do with it.

Please report privately first rather than opening a public issue, so a fix can ship before the details
are public.

## What this tool can reach

The kit runs on your own computer, with the same access as the person or AI assistant that runs it. It
reads the clips you point it at and writes its work and finished videos to its own folders. It runs
programs installed on your computer, such as ffmpeg and Node.js. Installing it downloads packages from
npm and a headless browser, and downloading a sample clip from a link uses yt-dlp.

The assistant instructions in this repository (`AGENTS.md`, `skills/`) are read and followed by AI
assistants. Treat a change to them like a change to code.

## Supported versions

Only the latest version on the `main` branch receives fixes.
