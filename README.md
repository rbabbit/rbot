# RBot for Warzone 2100

This private recovery snapshot covers RBot and the wz2100.uk lobby, battle log and 4D player. Start with the [recovery guide](recovery/README.md). Use the recovery script to assemble a fresh Linux tree. The repository also contains historical files that should stay out of production.

## Current release

* [flamer+cannon winning bot](server/opt/opa-3v3/gatehold-810e8d3a/controller.js) is a separate fixed strategy for hosting and joining. Select it as `gatehold` in the lobby. RBot Learning remains the default. The script requests two gate rows. The reported wall appearance in multiplayer remains unverified.
* RB Useful FFA uses a separate VTOL-disabled host. Both new executables are included in offline recovery.

* [counter-e592af](server/opt/opa-3v3/counter-e592af/controller.js) runs under the internal style `original-repair`. [Hosting and joining](server/opt/opa-3v3/auto) use the same 27 movement parameters. The RBot host limit is 90 minutes.
* The [movement checkpoint](checkpoints/motion-counter-e592af.json) has 21 recorded games and 11 learning updates. These are counters, not 11 promotions. The snapshot preserves the champion, aggregate evidence and attempt counts. Pending trial work, match identifiers, player memories and credentials are excluded.
* [Local evaluation](lab/current/RBot-Plasma/extreme/camp91/coin/repair/versus/revised) recorded 25 wins against the scripted camp opponent and 24 against BFC rockets. These scores describe the local test opponents only. Run `python3 recovery/results.py` to recount the saved CSV files.
* [Replay and site](server/srv/wz2100/public/bot) includes the battle log, V6 viewer, battle camera, research, model atlases, music and sound controls. [Capture and archive](server/opt/opa-3v3/auto) includes the 600-second cutoff, idle uploads and on-demand retrieval. The live service starts render5.py with capture6 and pack6. Keep the three-hour timeout drop-in.
* [Current engine changes](engine/current) accompany the [pinned upstream revision](engine/revision). [Lab](lab/current) holds development tools, scripts, opponents, camera sources and evaluation records. Some experiments rely on local paths and omitted raw logs. Never run historical deployment or cleanup scripts against production.
* The [previous release notes](BASELINE.md) describe the protected 50/50 release. Its sources, earlier learning experiments and original controllers remain in this history. The existing verify.py checks that baseline. Use recovery/smoke.py for the current release.

Keep this repository private. Preserve the [Warzone licence](engine/COPYING), [additional notices](engine/COPYING.NONGPL), other bundled credits and [BFC notice](server/opt/opa-3v3/front-1cc57ee8/BFC-LICENSE).
