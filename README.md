---
name: travel-video-factory
description: Use when cleaning talking-head videos, transcribing spoken content, or preparing modular travel-video workflows for scripted explainers, vertical short videos, or future UI automation.
---

# Travel Video Factory

## Overview
Use this skill for the current `travel-video-factory` toolchain. It packages a stable Whisper + FFmpeg runtime, a talking-head cleanup pipeline, and a codebase intended to grow into a modular travel-video production system.

## When to Use
- A user gives a video path and wants pauses or filler words cleaned up
- A user wants a transcript from a local talking-head video
- A user wants a cleaned export from a local speaking video
- A user wants to extend the modular travel-video pipeline or prepare it for UI / mini-program work

Do not use this skill for general web video downloading or platform publishing.

## Stable Installation
- Runtime root: `C:\Tools\travel-video-factory`
- Python environment: `C:\Tools\travel-video-factory\.venv`
- App code: `C:\Tools\travel-video-factory\app`
- FFmpeg: `C:\Tools\ffmpeg\bin\ffmpeg.exe`
- Whisper models: `C:\Tools\whisper-models`

The code prefers:
1. `TVF_FFMPEG_EXE`
2. `ffmpeg` from `PATH`
3. bundled `imageio-ffmpeg`

Whisper models prefer:
1. `WHISPER_MODELS_DIR`
2. Whisper default cache

## Entrypoints

### 1. Cleanup
Transcribe, clean pauses, and export a cleaned talking-head video.

```powershell
& 'C:\Tools\travel-video-factory\.venv\Scripts\python.exe' `
  'C:\Users\Administrator\.codex\skills\travel-video-factory\scripts\run_talking_head_cleanup.py' `
  'C:\path\to\input.mp4' `
  'C:\path\to\output.cleaned.mp4'
```

### 2. Transcribe
Only transcribe a local talking-head video.

```powershell
& 'C:\Tools\travel-video-factory\.venv\Scripts\python.exe' `
  'C:\Users\Administrator\.codex\skills\travel-video-factory\scripts\run_talking_head_transcribe.py' `
  'C:\path\to\input.mp4'
```

### 3. Diagnose
Inspect transcript quality, removed segments, and silence patterns.

```powershell
& 'C:\Tools\travel-video-factory\.venv\Scripts\python.exe' `
  'C:\Users\Administrator\.codex\skills\travel-video-factory\scripts\run_talking_head_diagnose.py' `
  'C:\path\to\input.mp4'
```

### 4. Env Info
Show the stable runtime locations used by the skill.

```powershell
& 'C:\Tools\travel-video-factory\.venv\Scripts\python.exe' `
  'C:\Users\Administrator\.codex\skills\travel-video-factory\scripts\show_runtime_info.py'
```

### 5. Montage Cut Plan
Build a rhythm-aware montage cut blueprint from a JSON payload.

```powershell
& 'C:\Tools\travel-video-factory\.venv\Scripts\python.exe' `
  'C:\Users\Administrator\.codex\skills\travel-video-factory\scripts\run_montage_cut_plan.py' `
  'C:\path\to\montage-input.json'
```

### 6. Montage Export Policy
Build final montage export policies, including shot timing density and cadence.

```powershell
& 'C:\Tools\travel-video-factory\.venv\Scripts\python.exe' `
  'C:\Users\Administrator\.codex\skills\travel-video-factory\scripts\run_montage_export_policy.py' `
  'C:\path\to\montage-input.json'
```

The cleanup script prints a JSON payload with:
- transcript segments
- removed segments
- risky cuts
- ffmpeg command
- output path

## Current Scope
- Stable local runtime for Whisper + FFmpeg
- Talking-head transcription
- Pause cleanup and cleaned export
- Modular Python codebase for future expansion

## Rule Assets
- Read [references/talking-head-rules.md](references/talking-head-rules.md) when improving talking-head cleanup, subtitle layout, or A-roll / B-roll editing logic.
- Read [references/talking-head-rules.yaml](references/talking-head-rules.yaml) when converting those rules into code, configs, heuristics, or future UI controls.
- Read [references/montage-rules.md](references/montage-rules.md) when building music-first montage logic, destination showcases, or weak-voiceover travel edits.
- Read [references/montage-rules.yaml](references/montage-rules.yaml) when turning those montage rules into code, configs, or future timeline automation.

## Extension Notes
- For UI work, keep `C:\Tools\travel-video-factory\app` as the stable backend root
- Put any future web or mini-program adapter outside the skill folder and call the backend through the stable Python entrypoints
- Treat the current cleanup pipeline as the first productionized module, not the full factory
