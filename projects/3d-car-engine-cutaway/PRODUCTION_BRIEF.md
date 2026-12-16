# 3D Car Engine Cutaway — Production Run

## Goal
Create a 12-second, 1920×1080, 30 fps 3D mechanical cutaway demonstration of an inline-four car engine. The viewer sees the outer casing, then the pistons and connecting rods, then the crankshaft and flywheel moving in synchronization.

## Shot sequence
- 00:00–00:02.5 — Establish the complete engine assembly and translucent outer casing.
- 00:02.5–00:05.5 — Reveal four cylinders, reciprocating pistons, and connecting rods.
- 00:05.5–00:08.8 — Emphasize the rotating crankshaft and flywheel.
- 00:08.8–00:12.0 — Hold on the full cutaway with the cycle label.

## Visual direction
Cinematic engineering visualization: dark graphite studio, cool rim lighting, brushed alloy, steel, copper and restrained amber highlights. Camera orbit is subtle and deterministic. No stock footage or generated assets are required.

## Render contract
- Renderer: repository's existing Playwright/Chromium + FFmpeg pipeline.
- Output: H.264 MP4, 1920×1080, 30 fps, 12 seconds.
- Poster: WebP.
- CI runner: GitHub-hosted ubuntu-latest.
- GPU: not assumed; hardware acceleration is not guaranteed on this runner.
- Deliverable: GitHub Actions artifact named 3d-car-engine-cutaway, retained for 14 days after a successful run.

## Evidence required before PASS
1. GitHub Actions run exists and finishes successfully.
2. Test step passes.
3. Render step exits successfully.
4. Artifact contains the MP4 and poster.
5. MP4 can be downloaded and inspected. Until these are verified, status remains RUNNING / NOT VERIFIED.
