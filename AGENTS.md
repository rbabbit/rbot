# T3 bot working rules

Apply these instructions to Warzone 2100 T3 development, evaluation and handovers. Keep the original BFC opponent, other bots and live services unchanged unless the user expressly requests changes to them.

## Before editing

- Respect "stop" and "no work yet". A question, audit or request to record a preference does not authorise implementation, games, training or deployment.
- Read the latest handover, engine report, replay and actual packaged bot before relying on older notes. Identify the candidate, opponent, engine version, map, starting conditions and last known working fallback. Check which code produced the package.
- Reproduce the issue with existing evidence first. Make one short checklist covering related causes and acceptance checks. Resolve connected defects together. Preserve the fallback and compare the full change against it before spending time on games.
- Use the installed engine's multiplayer stats, API behaviour and proven controllers as references. Check version differences against the supplied engine source. Prefer existing mechanics. Explain any deliberate capability removal and its effect before making it.

## Preserve capabilities

- Trace each capability from prerequisites and research priority through unlock, design, factory selection, order, completed unit and use in combat. Include bodies, propulsion, upgrades, cyborgs and defences. Check whether a branch is actually reachable in the selected strategy.
- For Cannon, check conventional cannons, Needle Gun, Rail Gun, Gauss Cannon, Plasma Cannon and applicable cyborg and defence options. Preserve the ability to choose them when legal. A strategy preference must not silently delete options.
- Derive expected coverage independently from engine data and the reference controller. A test that imports the candidate's own shortened list can pass while an entire weapon family is missing. Check for missing, invalid, obsolete and unreachable IDs. Confirm the check catches a deliberately omitted capability in an isolated test.
- Preserve the requested full-base opening. Count starting and queued trucks towards 15. Reserve four of those trucks for repair centres beside factories, leave exits clear and complete the gate, walls and armed defences before combat production. Verify exposed trucks retreat, wait for safe routes and resume useful work. Check recovery if a builder, factory, prerequisite or site is lost. Treat other starting conditions separately.

## Verify decisions and learning

- Trace proposed actions through accepted engine orders and observed results. Distinguish a blocked or overwritten decision from a completed task. Check targeting of units and structures, repair, retreat, recycling, production and research.
- Reconcile rewards against engine-credited kills, losses and structure damage. Disappearing IDs can include recycled units. Do not credit unexecuted work or label missing observations as kills.
- Check model inputs, action eligibility, selected actions, overrides and actual effects. Investigate constant choices, unreachable branches and mismatched training inputs. Identify which actions are scripted and which the model controls.
- Keep training and evaluation separate. Record whether weights changed. Frozen evaluation, imitation scores and predicted alternatives alone do not demonstrate learning or improved play.

## Control time and cost

- Reuse the validated fixture and existing evidence. Check the affected paths first. Once stable, verify the exact delivery build in the native engine. Avoid repeating unrelated suites or launching large runs to diagnose a known defect.
- Respect the requested time, game count, concurrency and reporting limits. If a check stalls or repeats the same failure, diagnose the cause before retrying. Separate fixture failures from gameplay defects. Do not silently expand a run.
- For the established Cannon benchmark, use the unchanged BFC Trainer Rox opponent, Medium, full bases, T1, RO_1v1Full_FIX and a 90-minute game limit unless directed otherwise. Verify both slots, package hashes, distinct seeds and replay provenance. Keep pilots separate from scored matches.
- Judge competitive improvement by actual results against a comparable baseline. Report wins, losses, draws, relevant failures and replay evidence. Never claim success from a build, a single promising replay or longer survival alone.
- Keep replies brief and factual. State uncertainty, correct errors directly and avoid repeated assurances or requests for decisions already made. Leave a concise handover with the current build, verified results, unresolved defects and the next necessary check so the user does not have to repeat the investigation.
