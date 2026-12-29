// Append to a disposable Warzone JS controller for observation collection.
// One JSON record per tick. The engine supplies gameTime and the scripting API.
function neuralObserve() {
    const units = enumDroid(me);
    const structures = enumStruct(me);
    const labs = enumStruct(me, RESEARCH_LAB);
    const factories = enumStruct(me, FACTORY);
    const record = {
        version: 1, time: gameTime, player: me,
        power: playerPower(me), queuedPower: queuedPower(me),
        units: units.length, structures: structures.length,
        labs: labs.length, idleLabs: labs.filter(s => s.status === BUILT && structureIdle(s)).length,
        factories: factories.length,
        idleFactories: factories.filter(s => s.status === BUILT && structureIdle(s)).length
    };
    debug("NEURAL_OBS@" + JSON.stringify(record));
}
setTimer("neuralObserve", 2000);
