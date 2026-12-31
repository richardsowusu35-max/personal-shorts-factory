# Mission 001 — Sample Media Smoke Test 001

Date: 2026-12-31

## Input
- Uploaded source: `1000096212.mp4` (kept outside GitHub)
- Duration: 251.657868 seconds (4m 11.7s)
- Size: 21,073,031 bytes
- Video: H.264, 576×1024, 9:16, 30 fps
- Audio: AAC, stereo, 44.1 kHz

## Tests and results
| Test | Result | Evidence |
|---|---|---|
| Source FFprobe inspection | PASS | Video and audio streams detected |
| Full source decode | PASS | FFmpeg exit code 0; no decode errors |
| Five 20-second test renders | PASS | All five FFmpeg invocations exited 0 |
| Output stream inspection | PASS | Each output has H.264 video and AAC audio |
| Portrait geometry | PASS | Each output is 576×1024 (9:16) |
| Output frame rate | PASS | Each output is 30 fps |
| Full output decode | PASS | All five output files decoded with exit code 0 |
| Silence scan | No events detected | No silence >=0.5 s below -35 dB detected |

## Candidate windows
The five test windows start at 10, 55, 105, 155, and 205 seconds; each is 20 seconds long. They are evenly spaced technical test windows, not AI-selected highlights.

## Limitations
- No speech recognition model was available in the execution runtime; no transcript or word timestamps were generated.
- No subtitle generation, semantic highlight ranking, face tracking, reframing, or editorial-quality review was performed.
- This smoke test used FFmpeg directly. It does not prove compatibility with ClippyMe or OpenShorts.
- Rights ownership/permission was not independently verified. Outputs remain local and unpublished.
- Public publishing remains disabled.

## Decision
PASS only for basic media ingest, decode, trim, encode, and output integrity.

NOT YET PASS for transcription, highlight intelligence, subtitles, reframing, end-to-end engine integration, editorial quality, or publishing.

## Next experiment
Install and pin a speech-recognition runtime in an isolated test environment; run E01 transcription against this source, evaluate word error rate against a manually checked reference segment, then test candidate timestamp alignment. Keep outputs local and unpublished.
