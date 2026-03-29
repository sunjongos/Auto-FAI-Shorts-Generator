# Auto-FAI-Shorts-Generator 🚀

A highly dynamic, intelligent, and interactive pipeline for automatically generating professional-quality YouTube Shorts using **FAI.AI** models, **Edge-TTS**, and **FFmpeg**. 

## Features
- 🎨 **Image-to-Video Engine**: Uses FAI's **Flux** to generate 8 pristine keyframes, then uses **Luma Dream Machine Ray-2** to breathe life into them (producing highly dynamic 5-second video clips).
- 🎶 **AI Automatic BGM Composer**: Integrated with **Stable Audio** to generate original, cinematic background ambient music tailored to your visual style on the fly.
- 🔤 **Edge-TTS with Cinematic Subtitles**: Perfect synchronization of subtitles (styled gracefully with shadow and translucent backgrounds for best readability in vertical mobile devices).
- 🛡️ **Self-Healing & Fault Tolerant**: Equipped with a robust `retry` handler logic to seamlessly recover from transient API or network failure drops.
- 🧹 **Garbage Collector**: Interactive post-rendering prompt cleanly wipes all fragmented 40MB+ working assets when done.

## Requirements
- `python >= 3.9`
- `ffmpeg` (must be installed on your operating system and accessible via PATH)
- A **fai.ai** account (`FAL_KEY` API Key required)

## Installation

1. **Clone the repository:**
   ```bash
   git clone https://github.com/sunjongos/Auto-FAI-Shorts-Generator.git
   cd Auto-FAI-Shorts-Generator
   ```

2. **Install Python dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

3. **Set up Authentication:**
   - Copy `.env.example` to `.env`
   - Paste your real API Key inside the `.env` file!
   ```bash
   cp .env.example .env
   ```

## Usage

Simply run:
```bash
python dynamic_fal_shorts.py
```

The terminal will launch carefully curated interactions:
1. **Choose Style**: Pick either `Photorealistic` (1) or `Studio Ghibli` (2).
2. **Choose BGM**: Do you want no music, pink noise, or let **Stable Audio** instantly compose 45 seconds of original theme music?
3. **Approve Renders**: After thumbnails generate, you have a gate to approve the results before initiating the high-cost video renders.

Enjoy your cinematic Shorts!

## Disclaimer
Your FAI.ai account will be charged standard credits for model inferences (Flux, Luma Ray-2, and Stable Audio). Ensure your account is funded.
