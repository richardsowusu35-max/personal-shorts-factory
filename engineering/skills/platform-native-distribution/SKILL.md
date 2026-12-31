---
name: platform-native-distribution
description: Use when adapting an approved short-form master for YouTube Shorts, Instagram Reels, TikTok and other authorized destinations.
---

# Platform-Native Distribution

## Purpose
Package a shared editorial master into platform-specific posts without assuming identical audiences, formats, metadata or ranking systems.

## Procedure
1. Confirm account authorization, destination eligibility, rights for footage/music/voice and platform API permissions.
2. Preserve a clean, watermark-free master. Keep platform-specific exports and captions as separate derived assets.
3. Adapt the first frame, pacing, caption placement, safe zones, cover, title, description, hashtags, audio treatment and call to action to each platform's current requirements.
4. Use native features only when relevant: search-friendly title/context, native Q&A, stitch/duet or remix where appropriate, and platform-native sound only with permitted use.
5. Make captions accurate, readable, correctly timed and safe from UI overlays.
6. Create a unique post record per destination with media hash, caption version, scheduled/published state, platform post ID and analytics source.
7. Use official APIs or an explicitly approved provider. Handle authorization scopes, rate limits, retries, idempotency and publication verification.
8. Require per-post human approval. Do not auto-publish by default.
9. Capture first-party analytics at consistent intervals; record publication age and distribution status.
10. Diagnose recommendation eligibility and policy restrictions before interpreting low reach as a content failure.

## Platform adaptation notes
- YouTube Shorts: optimize title/topic clarity, opening, retention and satisfaction; use channel analytics and engaged views where available.
- Instagram Reels: optimize watch time and sends/shares; avoid low-quality exports and third-party watermarks; use recommendation eligibility/account status.
- TikTok: align topic, opening, captions and sound with the intended For You audience; use native interactive formats only where appropriate.
- Do not claim a universal best posting time or hashtag count. Test against the creator's own audience.

## Required output
Per-platform post package, rights/approval record, publish receipt and analytics capture plan.

## Stop conditions
Unverified rights, account not authorized, platform policy conflict, missing human approval, invalid media profile or uncertain publish result.
