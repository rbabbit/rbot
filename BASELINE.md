# RBot for Warzone 2100

Source snapshot of the RBot Learning deployment for Warzone 2100 4.7.0. The [current controller](server/opt/opa-3v3/front-1cc57ee8/controller.js) is shared by the multiplayer host and headless joining client. Its SHA-256 is `1cc57ee8ee45c303741986c434364e3122a19305f6cb3a26b6eeaac4b16344e2`.

## Where to start

| Component | Source |
| --- | --- |
| RBot Learning | [Controller, starting policy and test opponents](server/opt/opa-3v3/front-1cc57ee8) |
| Movement learning | [Observations and candidate selection](server/opt/opa-3v3/auto/five_policy.py), [match handling](server/opt/opa-3v3/auto/motion.py), [comparisons](server/opt/opa-3v3/auto/trial5.py), [idle worker](server/opt/opa-3v3/auto/worker.py) |
| Multiplayer | [Hosting](server/opt/opa-3v3/auto/host.py), [joining](server/opt/opa-3v3/auto/vps_player.py), [idle cycle](server/opt/opa-3v3/auto/cycle.py) |
| Private lobby | [Page](server/opt/opa-3v3/panel), [API](server/opt/opa-3v3/panel_server.py) |
| Public results and replays | [Page](server/srv/wz2100/public/bot), [history](server/opt/opa-3v3/history.py), [archive and 60-day replay retention](server/opt/opa-3v3/auto/rbarchive.py) |
| Deployment | [Service definitions and web routes](server/etc), [engine changes](engine) |
| Protected versions | [35/35 baseline](lab/five/protected.js), [Original](server/opt/opa-3v3/original-d1f438ba), [Original Repair](server/opt/opa-3v3/original-repair-f411b078) |
| Experiments | [Local training](lab/five), [opponent model and tests](lab/murad), [earlier development](history) |

The lobby option **RBot Learning** retains the internal identifier `original-repair`. It uses the front-1cc57ee8 release. The separately stored Original Repair is an earlier build. Keep the baselines unchanged when developing a new release.

## Learning and evidence

The learner uses match telemetry to choose between programmed actions in 27 contexts covering timing, allocation, defence, retreat and flanking. Eligible matches can queue a change. The private worker compares it while idle and can promote, reject or roll back a policy. This process changes movement choices within the existing code.

The release starts from [prior.json](server/opt/opa-3v3/front-1cc57ee8/prior.json). The new release had no saved live updates at capture time. [Earlier aggregate learning](checkpoints/motion-five.json) belongs to the previous controller. Keep it separate from the new runtime state in motion-front1.json.

[Recorded results](lab/murad/front1/scores.json) on RO_1v1Full_FIX were 25/25 against BFC Trainer Rox and 25/25 against a replay-derived simulation of МУРАД, with alternating starts. These are local fixtures and do not predict a multiplayer win rate. Rows store opponent, fixture index, result, game seconds, kills, droids lost, fallback count and counter count.

From the repository root, run these offline checks with Python 3 and Node.js.

```sh
python3 -B verify.py
node lab/murad/fronttest.cjs server/opt/opa-3v3/front-1cc57ee8/controller.js
```

The first check rebuilds the controller from saved inputs, checks digests, movement offsets and recorded results. The second exercises movement with simulated game state on both sides. Neither starts a match.

## Recovery notes

This is a source backup. Keep game distributions, map files, credentials, runtime databases, multiplayer logs and replays outside Git. The server directory mirrors deployment paths. Recreate the service accounts, storage mounts, game runtime, library paths, Caddy user file and pilot key separately. Keep the lobby behind authentication. The two service drop-ins in opa-3v3.service.d are required. Review paths before enabling services. The historical scripts assume older directory layouts and some can start games.

* Use the [Warzone source](https://github.com/Warzone2100/warzone2100) at the commit in [engine/revision](engine/revision) with its submodules and Linux build dependencies. In a separate build directory with a clean checkout named src, apply engine/player.patch from inside that checkout. Run this repository's verify.py with the checkout path as its argument to generate src/rbot-controller.inc inside the checkout. Run engine/configure.sh from the build directory. The joining executable belongs at /opt/opa-3v3/front-1cc57ee8/engine.
* For the private evaluation build, additionally apply engine/trials.patch after player.patch in a separate checkout. This adds deterministic skirmish seeds and the north AI slot. The evaluator uses /opt/opa-3v3/movement-0814bb73/engine. Earlier controller sources are under history. The original joining engine, standard host executable, data and shared libraries are external runtime dependencies.
* The three map filenames and checksums are in auto/host.py under MODES. The local 50-game runner uses only 2c-RO_1v1Full_FIX.wz in lab/fixture/maps. Run from lab with `python3 murad/front.py new-run` only after setting RB_KIT to the matching Linux fixture kit with wz, data, lib and debugger. The GDB fixture uses a build-specific seed offset for wz SHA-256 `07439fc298437648991b4be15483036160d5334059e84d8ccfec7f3c060c1ccd`. Avoid using this fixture with other builds.
* The hosted lobby and joining client share the same policy. Review the service files, then run the release's verify.py in a staging environment with the matching engine and map installed before opening a lobby.

Warzone source changes retain the upstream [licence](engine/COPYING) and accompanying notices. BFC Trainer is included as a test opponent with its [CC0 notice](server/opt/opa-3v3/front-1cc57ee8/BFC-LICENSE).
