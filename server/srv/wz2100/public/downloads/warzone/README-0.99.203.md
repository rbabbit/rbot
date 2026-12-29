# Warzone 2100 Android 0.99.203

Battle activity and reliability
- Improved anonymous battle activity and result reporting.
- Retains pending reports for retry after temporary connection failures.
- Separates downloaded Maps activity from Single Player and records resumed play segments separately.
- Adds game-clock, combat and research details when the engine provides them.

Android 8.0+. Existing verified game-data cache is reused. First setup may require about 665 MiB of game data.

- Version code: 95000312
- APK size: 294,391,826 bytes
- SHA-256: `e59b0bd83dfb8e9bca889140cd0675f75a38de15c6488326fef925167ade2980`
- [Android source](https://github.com/rbabbit/wz-android/tree/v0.99.203)
- [Original Warzone 2100](https://wz2100.net/)

## Verification coverage

The retained signed APK reached an active native FFA battlefield. Terminal battle-report delivery, saved-state restoration and complete mode-by-mode gameplay coverage remain unverified. These notes describe implemented reporting paths rather than complete runtime coverage.
