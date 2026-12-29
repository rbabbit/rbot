# Warzone 2100 Android 0.99.205

Fresh Single Player FFA battle reports
- New FFA games retain results, kills and completed research in a durable outbox.
- Pending reports survive an app process stop and retry after connection failures.
- Starting technology is kept separate from research completed during play.
- Restored FFA and other modes retain the compatible existing reporting path.

Android 8.0+. Existing verified game-data cache is reused. First setup may require about 665 MiB of game data.

- Version code: 95000314
- APK size: 294,410,762 bytes
- SHA-256: `1bd02e1c6daf2d7d7f9599042a0ba9fa15cda0f133aa04513bd60b77f0b0002a`
- [Android source](https://github.com/rbabbit/wz-android/tree/v0.99.205)
- [Original Warzone 2100](https://wz2100.net/)

## Verification coverage

The exact signed APK completed a seeded native FFA fixture offline. Its real win, three unit kills and one newly completed research topic survived an app process stop and uploaded once to isolated VPS storage through production HTTPS. No fixture report was copied into public activity. Fresh FFA uses the new durable reporting; restored FFA and other modes retain schema2. Saved-game lineage, a larger six-player full-research run and a complete mode-by-mode gameplay pass remain unverified. This is a direct signed APK release, not a Google Play submission.
