# RO 1v1 on Warzone 2100 4.7

The live controller is the [T6 checkpoint 016](../../lab/neural/t6-scout-120/checkpoints/016/T6.wz). The manager starts a spectator referee and a local headless player named RBot. The public room uses RO 1v1. Both hosting slots and joining use the same executable. The other host maps keep their own rules.

## Ten-minute rule

The hosted RO 1v1 battle log, downloads and live learning require at least 10 minutes of game time. The lobby retains its private room log. A discarded game has no credited winner or training update. The archive checks the map, opponent, replay clock and closed room before removing short recordings from standard and versioned profiles. It leaves live files, malformed replays and conflicting evidence alone. The public website reads only the qualified results and listed archive. This rule also applies to learned outcomes for joined RO games. It does not apply to offline benchmarks.

Run `python3 -B engine/live/check_cutoff.py server/opt/opa-3v3` from the repository root on Linux for the isolated host, archive and listing checks. Run `python3 -B engine/live/check.py server/opt/opa-3v3/auto` to verify the learner gate. The 29 December deployment preserved match 775 at 606 seconds and removed 15 short recordings. The live check used existing public results and the isolated tests used synthetic reports. The next naturally completed short game can confirm the full live path.

## Learning

At script load the player asks for the latest output weights, two random seeds and a session tag through its local pipe. The compiled script keeps the tested T6 opening, scouting logic, feature networks and decision periods. The lobby can wait while a previous match finishes. A game in progress keeps its own copy of the weights.

[The learner](../../server/opt/opa-3v3/auto/live5.py) checks sampled actions against the seeds and policy probabilities. It checks phase changes and wave numbers for timing. The other eleven policy heads, including scouting and support, receive credit only for proposals with corresponding T5 use receipts. An accepted order does not establish that the unit survived or the building finished.

Only decisive two-player games against a non-AI slot on the exact RO_1v1Full_FIX map with T1, full bases, high power, no mods, no scavengers and no alliances qualify. The final engine clock must reach 600,000 milliseconds. Timeouts and cheat flags disqualify a game. The host uses the referee report. Joined games use the client's end report. The game can count a peer disconnect as a win. A rated match with no eligible decisions adds no update.

The outcome is +1 or -1, with the lab's two bounded adjustments from unit and structure kills and losses. For live play the learner takes a single online gradient step with a running reward baseline. The output weights can move up to 0.12 each from the original. This differs from offline batch training. Simultaneous sessions merge their gradients into the latest state under one lock. Historical matches and old movement trials are excluded.

## Recovery and storage

The packaged executable is restored by [the recovery tool](../../recovery/README.md). The source patch uses the revision in engine/revision. Run embed.py with the destination src/src/rbot-controller.inc in the patched source tree. It verifies the package SHA-256 and generates the matched seed JSON. Keep the previous binary available until the rebuilt client passes the isolated check.

Leave rbot-eval.timer and rbot-eval.path disabled. Keep rbarchive and rb4 enabled. The 128 MiB bot volume and 768 MiB replay volume cap these data areas at 939,524,096 bytes together. They do not cover installed programs or the rest of the VPS.

The live service starts at zero with the seeded policy if no checkpoints exist. Keep /var/lib/rblab/live6.json and live6.prev private. Each file is limited to 64 KiB, with one bounded temporary file used during replacement. Back them up separately to resume progress. Keep the old live5.json and live5.prev as T5 fallback data. The internal live5 module name, engine path and LIVE5 messages remain stable for the host and join clients. T6 expects 28 numeric entries, with 34 inputs for timing and 42 for other decisions. Restore a verified T6 checkpoint as live6.json with the service stopped, owned by opa-3v3 with mode 0600. Validate it with live5.read() before restarting. No raw decision logs, player identities or per-game training archives are needed.

## Checks

Run python3 -B engine/live/check_t6.py to verify the packages and replay the four frozen decision streams without changing weights. Run python3 engine/live/check.py server/opt/opa-3v3/auto for the isolated learner tests. Use recovery/smoke.py for an offline restore and host and join command checks. Run private_pair.py only in a disposable, network-disabled Linux container with the staged opt tree mounted read-only at /opt. It starts two controlled clients on loopback and disconnects the test peer to exercise the end report. That result measures integration only.
