# MADIAD Reels Lite

Turn raw phone clips into a finished 9:16 video for TikTok, Reels or Shorts. An AI coding assistant on your computer (Claude Code, Codex or similar) watches the clips, writes the edit plan and runs the kit.

[Tiếng Việt](README.vi.md)

![Board of 40 numbered effects](mau/BANG-HIEU-UNG.jpg)

## What it does

- Builds a 1080×1920, 30 fps video with a thumbnail, an animated opening, captions, transitions, sound effects, background music and a closing card
- Includes 40 numbered effects, 85 sound effects and 10 music tracks
- Checks each video for size, length, loudness and required elements before handing it over
- Remembers your preferences for the next video
- Measures a public sample clip so the assistant can save its style

## Install

You need macOS, Windows or Linux, Python 3.8 or later, ffmpeg, Node.js 22 or later, and about 1 GB of free disk space. Installing needs an internet connection.

With an assistant, open it in an empty folder and say:

> Install this reels kit for me: https://github.com/madiadteam/madiad-reels-lite

By hand:

```bash
git clone https://github.com/madiadteam/madiad-reels-lite
cd madiad-reels-lite
python3 reels.py kiem   # check: lists what is missing and how to install it
python3 reels.py cai    # install the effects renderer (Hyperframes and GSAP from npm) and a headless browser
python3 reels.py kiem   # must end with SAN SANG (ready)
```

## Use

Ask your assistant, for example:

> Make a reel from the clips in Videos/rice-cooker. Captions in English. End with our shop name.

Or build a test video from the included sample clips:

```bash
python3 reels.py nhanh mau/hop-thuy-tinh.mp4 mau/noi-com.mp4 mau/nguoi-gioi-thieu.mp4 \
  --ten sample --tieu-de "New kitchen range|see it now" \
  --chu "Glass food box|Rice cooker|Soft rice|Keeps food fresh|Easy every day" \
  --ket "Your Shop|Your address" --theo-doi "Follow for more"
```

The video and its thumbnail land in `thanh-pham/`. Command names are Vietnamese: `kiem` check, `cai` install, `doc` read a clip, `dung` build from a plan, `nhanh` quick build, `kiem-tra` check a video, `hoc` learn from a sample. For English speech, run `python3 reels.py doc <clip> --ngon-ngu en`.

Turning speech into captions is optional and needs `faster-whisper`; downloading a sample clip from a link needs `yt-dlp`.

## What it does not do

- It does not work with a chat assistant in a web page: the assistant must be able to run commands on your computer
- It has no synthetic voiceover, background removal or face tracking
- It does not post to social networks
- Fonts and effects were designed for Vietnamese. English works; non-Latin scripts are untested
- Tested on macOS (Apple Silicon) and Debian Linux; not tested on a Windows machine
- The full guide, the effect list and the assistant instructions are written in Vietnamese

## Your footage

The kit edits on your computer and does not upload your clips. Your AI assistant does read still frames and transcript text to plan the edit, so those reach the assistant's provider under its terms. Original clips are only read.

## Documentation

[Full guide](docs/HUONG-DAN.md) · [Effect list](docs/BANG-HIEU-UNG.md) · [Edit plan format](docs/KE-HOACH.md) · [Sources and licences](docs/NGUON-GIAY-PHEP.md) · [Assistant instructions](AGENTS.md)

## Contributing

You can send a change: read [CONTRIBUTING.md](CONTRIBUTING.md) first.

## Licence

Code: MIT ([LICENSE](LICENSE)). Music, sound effects and sample clips: CC0 1.0. Fonts: SIL Open Font License 1.1. Hyperframes (Apache-2.0) and GSAP (GreenSock no-charge licence) are downloaded from npm during installation and are not part of this repository.

Made by [MADIAD](https://madiad.com/en/capabilities).
