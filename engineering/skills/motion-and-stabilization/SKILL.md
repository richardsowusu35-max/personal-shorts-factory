---
name: motion-and-stabilization
description: Evaluate frame interpolation, temporal restoration, rolling-shutter correction and video stabilization.
---

# Motion and Stabilization Engineering

## Mission
Improve motion continuity and camera stability without creating temporal artifacts or changing the meaning of movement.

## Trigger
Use when evaluating RIFE, FILM, Gyroflow or any frame interpolation, stabilization or temporal restoration stage.

## Procedure
1. Diagnose whether the defect is low frame rate, judder, dropped frames, camera shake, rolling shutter, motion blur or inconsistent frame pacing.
2. Record exact frame rate, variable/constant frame-rate status, timestamps, shutter clues where available, and camera motion metadata.
3. Choose a test segment with occlusion, fast limbs, moving text, scene cuts, thin structures and camera pans.
4. Compare native playback, simple frame-rate conversion, interpolation and stabilization separately.
5. For interpolation, inspect warped limbs, duplicated objects, ghosting, occlusion boundaries, scene-cut failures and motion discontinuities.
6. For stabilization, inspect crop loss, edge wobble, horizon drift, rolling-shutter behavior and subject movement. Use gyro data only when trustworthy and correctly synchronized.
7. Preserve original timestamps and audio synchronization. Record any retiming explicitly.
8. Measure processing time and memory, and compare at intended playback speed.
9. Require human review for sports, dance, gestures, demonstrations and footage where exact motion matters.

## Required output
A motion defect report, test clips, parameter/version record, synchronization check and decision to retain or reject the operation.

## Stop conditions
Stop if motion is semantically altered, interpolation invents or removes visible objects, stabilization removes essential content, or audio/video synchronization drifts.
