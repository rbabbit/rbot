# RBot for Warzone 2100

This public recovery snapshot covers the RBot project, neural lab, wz2100.uk website, lobby, battle log and 4D player. Start with the [recovery guide](recovery/README.md). Use the recovery script to assemble a fresh Linux tree. The repository also contains historical files that should stay out of production.

## 29 December 2026 live player

RO 1v1 runs [T6 checkpoint 016](lab/neural/t6-scout-120/checkpoints/016/T6.wz) with [trained weights and optimizer state](lab/neural/t6-scout-120/checkpoints/016/state.json). See the [20-game test and replays](lab/neural/t6-scout-120/README.md) and [live learner](engine/live/README.md). The ten-minute minimum applies to live RO results and learning.

## Earlier backup

- [Recover and verify the neural lab](lab/neural/README.md). The 59 historical policy packages include the four bot versions available on the server at snapshot time.
- [T5 benchmark and audit](lab/neural/t5-comparison/Audit.md) with [final T5](lab/neural/t5-comparison/checkpoints/060/T5.wz), [trained state](lab/neural/t5-comparison/checkpoints/060/state.json), [T4 fallback](lab/neural/t5-comparison/t4-frozen/T4.wz), [trainer](lab/neural/warzone-neural/t3_learning/generation2/t5_learning.py) and [match replays](lab/neural/t5-comparison/replays). T5 remains the fallback. Private live checkpoints stay on the VPS.
- [Website](server/srv/wz2100/releases/website-googleplay-20261207T215501Z/public), [replay viewer](server/srv/wz2100/public/bot), [lobby](server/opt/opa-3v3/panel) and [replay archive code](server/opt/opa-3v3/auto) include the December 28 replay recovery changes. Run the offline staging script to expand generated maps, equipment, records and artwork.
- The published repository deliberately excludes login details, private player data, server databases, live multiplayer archives and Android download payloads. The included replays are local bot matches.

## Server and earlier releases

* [flamer+cannon winning bot](server/opt/opa-3v3/gatehold-810e8d3a/controller.js) is a separate fixed strategy for hosting and joining. It is retained for offline recovery only. The script requests two gate rows. The reported wall appearance in multiplayer remains unverified.
* RB Useful FFA uses a separate VTOL-disabled host. Both new executables are included in offline recovery.

* [counter-e592af](server/opt/opa-3v3/counter-e592af/controller.js) is the retired 27-parameter movement player. [Hosting and joining](server/opt/opa-3v3/auto) both use the live T5 player. The RBot host limit is 90 minutes.
* The [movement checkpoint](checkpoints/motion-counter-e592af.json) has 240 recorded games and 148 learning updates. These are counters, not 11 promotions. The snapshot preserves the champion, aggregate evidence and attempt counts. Pending trial work, match identifiers, player memories and credentials are excluded.
* [Local evaluation](lab/current/RBot-Plasma/extreme/camp91/coin/repair/versus/revised) recorded 25 wins against the scripted camp opponent and 24 against BFC rockets. These scores describe the local test opponents only. Run `python3 recovery/results.py` to recount the saved CSV files.
* [Replay and site](server/srv/wz2100/public/bot) includes the battle log, V6 viewer, battle camera, research, model atlases, music and sound controls. [Capture and archive](server/opt/opa-3v3/auto) includes the 600-second cutoff, idle uploads and on-demand retrieval. The live service starts render5.py with capture6 and pack6. Keep the three-hour timeout drop-in.
* [Live engine changes](engine/live) accompany the [pinned upstream revision](engine/revision). [Lab](lab/current) holds development tools, scripts, opponents, camera sources and evaluation records. Some experiments rely on local paths and omitted raw logs. Never run historical deployment or cleanup scripts against production.
* The [previous release notes](BASELINE.md) describe the protected 50/50 release. Its sources, earlier learning experiments and original controllers remain in this history. The existing verify.py checks that baseline. Use recovery/smoke.py for the current release.

Keep credentials and private data outside this public repository. Preserve the [Warzone licence](engine/COPYING), [additional notices](engine/COPYING.NONGPL), other bundled credits and [BFC notice](server/opt/opa-3v3/front-1cc57ee8/BFC-LICENSE).
