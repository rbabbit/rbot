// Concatenate after policy_actor.js, before the disposable controller.
// Policy action changes the order of existing research priorities.
let neuralTick = -1, neuralChoice = 0;
function neuralResearchOrder(topics) {
    const tick = Math.floor(gameTime / 2000);
    if (tick !== neuralTick) {
        neuralTick = tick;
        const labs = enumStruct(me, RESEARCH_LAB);
        const obs = [
            Math.min(1, Math.max(0, playerPower(me) / 10000)),
            labs.length ? labs.filter(s => s.status === BUILT && structureIdle(s)).length / labs.length : 0,
            Math.min(1, enumDroid(me).length / 150)
        ];
        const logits = neuralLogits(obs);
        const a = Math.exp(logits[0] - Math.max(...logits));
        const b = Math.exp(logits[1] - Math.max(...logits));
        neuralChoice = Math.random() < a / (a + b) ? 0 : 1;
        debug("NEURAL_STEP@" + JSON.stringify({time: gameTime, obs, action: neuralChoice}));
    }
    return neuralChoice === 0 ? topics : topics.slice().reverse();
}
