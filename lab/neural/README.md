# Restoring the neural bot lab

The current RO 1v1 player uses [T6 checkpoint 016](t6-scout-120/README.md). T5 was its live predecessor. The historical BFC comparison below is a different experiment.

| What to recover | Location |
| --- | --- |
| T6 package and optimizer state | [Checkpoint 016](t6-scout-120/checkpoints/016/) |
| Tested T5 weights and optimizer state | [Checkpoint 60](t5-comparison/checkpoints/060/state.json) |
| T5 package with default sampler seed | [T5.wz](t5-comparison/checkpoints/060/T5.wz) |
| Original T4, its revision and archives | [Preserved T4](t4-preserved/) |
| T4 timing model at the pause | [Frozen T4](t5-comparison/t4-frozen/) |
| T5 results, decision analysis and replay examples | [Audit](t5-comparison/Audit.md) |
| T5 per-game files, including pilot and excluded attempt | [Comparison](t5-comparison/) |
| Earlier T4 run stopped at 156 verified matches | [T4 timing](t4-timing-500/) |
| Neural models, JS policy, trainer, validation, dashboards and match runner | [Generation 2](warzone-neural/t3_learning/generation2/) |
| Historical policies and packages | [Bot versions](warzone-neural/bot-versions/) |
| BFC fixture, test setup, debugger commands and map | [Fixture](fixture/) |

## Read and verify

Clone the repo into a new directory. The replay links on the saved scoreboards work from disk. No new games are needed. From the repository root with Python 3.12 or newer, run the command below. It checks hashes and game counts and reads compressed match evidence without installing anything.

    python -B lab/neural/recover.py

To also extract the archives, choose an unused directory outside the checkout. Allow at least 5 GB of free space.

    python -B lab/neural/recover.py --extract ../rbot-evidence

The extracted tree contains the engine reports, per-frame bot logs and outcomes under t5-comparison/native and t4-timing-500/native. Folder numbers are attempt IDs (idx in results), not scoreboard slots. The legacy archive recreates the generated JS and WZ packages for 1,119 previous T3 attempts under t3-bot. Common scripts and weights compress well when archived together. Per-game results, policy proposals, accepted actions, individual replay files, training inputs, checkpoints and evaluation results are in the checkout. Recovery does not change embedded machine paths or the historical data.

T5 used 60 training games. The comparison used 20 frozen T5 and 20 frozen T4 games against BFC. The pilot and one BFC script error remain separate from scored results. The individual match packages have their own sampler seeds. The T5 harness intentionally uses t4.js as its entrypoint. Do not load both packages in a common game profile.

## Reconstructing the original test environment

For reproducing training code, copy this directory as a unit to an isolated workspace. Keep archived evidence read-only. The scripts refer to a Windows and WSL2 setup, including absolute job and engine paths from the test machine. They are historical runners, not portable installers. Do not start the runner on top of completed runs. The evidence can be verified without any of these runtime dependencies.

The T5 checks used Python 3.12, NumPy 2.5.5 and Node v24.22.3. Earlier models used stable-baselines3 2.9.2, PyTorch 2.16.0+cpu and Gymnasium 1.4.0. The native harness used Ubuntu 24.04 in WSL2, bubblewrap, GDB and Warzone 2100 4.7.0. See [external_runner.py](warzone-neural/external_runner.py) and [native.py](warzone-neural/t3_learning/generation2/native.py) before changing paths.

The [offline server restore](../../recovery/README.md) also stages the matching wz binary, base.wz and mp.wz under opt/opa-3v3. The SHA-256 of wz is 07439fc298437648991b4be15483036160d5334059e84d8ccfec7f3c060c1ccd. The lab fixture belongs under C:/llama/install/wz/fixture in the original layout. Job paths in JSON identify original scratch directories. Use the extracted per-attempt files for archived telemetry. Preserve the frozen weights as the comparison reference. Do not train on the 40 evaluation results.

Excluded from the public snapshot are deployment keys and credentials, live account or player records, private upload histories, machine-specific environments, transient locks and UI screenshots. Historical T3 documentation uses a portable home path. The original T4 fallback archives retain their original checksums.
