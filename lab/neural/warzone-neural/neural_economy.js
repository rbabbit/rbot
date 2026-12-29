// Appended to the exported actor in a disposable training controller.
// 0 permits new research spending, 1 defers it briefly. Existing work continues.
let economyTick = -1, economyAction = 0, economyDeferrals = 0;
function neuralAllowResearch() {
    const tick = Math.floor(gameTime / 2000);
    if (tick !== economyTick) {
        economyTick = tick;
        if (economyDeferrals >= 2) {
            economyAction = 0;
            economyDeferrals = 0;
        } else {
            const labs = enumStruct(me, RESEARCH_LAB);
            const power = Math.max(0, playerPower(me));
            const queued = Math.max(0, queuedPower(me));
            const obs = [Math.min(1, power / 10000),
                labs.length ? labs.filter(s => s.status === BUILT && structureIdle(s)).length / labs.length : 0,
                queued / Math.max(1, power + queued)];
            const logits = neuralLogits(obs);
            const p = 1 / (1 + Math.exp(logits[1] - logits[0]));
            economyAction = Math.random() < p ? 0 : 1;
            economyDeferrals = economyAction === 1 ? economyDeferrals + 1 : 0;
            debug("ECON_STEP@" + JSON.stringify({time: gameTime, obs, action: economyAction}));
        }
    }
    return economyAction === 0;
}
