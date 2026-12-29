// Spatial and infrastructure policy for friendly units.
let navTick = -1, navAction = null, navPrevious = {}, navProbe = null;
const navClamp = (v, lo, hi) => Math.max(lo, Math.min(hi, v));
function navPlan() {
    const tick = Math.floor(gameTime / 8000);
    if (tick === navTick) return navAction;
    const units = enumDroid(me).filter(guns);
    const scale = Math.max(1, Math.hypot(mapWidth, mapHeight));
    const center = units.length ? {
        x: units.reduce((s, d) => s + d.x, 0) / units.length,
        y: units.reduce((s, d) => s + d.y, 0) / units.length
    } : home;
    const spread = units.length ? units.reduce((s, d) => s + distance(d, center), 0) / units.length : 0;
    const moved = units.filter(d => navPrevious[d.id] && distance(d, navPrevious[d.id]) > 1).length;
    const labs = enumStruct(me, RESEARCH_LAB);
    const oil = enumStruct(me, "A0ResourceExtractor").length;
    const generators = enumStruct(me, "A0PowerGenerator").length;
    const obs = [
        center.x / Math.max(1, mapWidth - 1), center.y / Math.max(1, mapHeight - 1),
        Math.min(1, distance(center, home) / scale), Math.min(1, distance(center, goal) / scale),
        Math.min(1, spread / 20), Math.min(1, units.length / Math.max(1, getDroidLimit(me))),
        units.length ? units.filter(d => d.order === DORDER_MOVE).length / units.length : 0,
        units.length ? moved / units.length : 0,
        Math.min(1, Math.max(0, playerPower(me)) / 10000),
        Math.min(1, gameTime / 1200000), uy > 0 ? 1 : 0,
        Math.min(1, labs.length / 5), Math.min(1, generators / 5),
        Math.min(1, oil / Math.max(1, generators * 4))
    ];
    const logits = neuralLogits(obs);
    let offset = 0;
    navAction = [3, 3, 3, 3].map(n => {
        const part = logits.slice(offset, offset + n);
        offset += n;
        const max = Math.max(...part);
        const weights = part.map(v => Math.exp(v - max));
        let sample = Math.random() * weights.reduce((a, b) => a + b, 0);
        for (let i = 0; i < n; i++) {
            sample -= weights[i];
            if (sample <= 0) return i;
        }
        return n - 1;
    });
    navTick = tick;
    navPrevious = {};
    for (const d of units) navPrevious[d.id] = {x: d.x, y: d.y};
    if (navProbe) {
        const d = units.find(u => u.id === navProbe.id);
        if (d) debug("NAV_PROGRESS@" + JSON.stringify({
            id: d.id, from: navProbe.from, to: {x: d.x, y: d.y},
            target: navProbe.target, time: gameTime
        }));
        navProbe = null;
    }
    debug("NAV_STEP@" + JSON.stringify({time: gameTime, obs, action: navAction}));
    return navAction;
}
function navInfrastructure(idle, spend) {
    if (!idle.length || spare() < 100) return;
    const choice = navPlan()[3];
    if (choice === 0) return;
    const all = enumStruct(me);
    const labs = enumStruct(me, RESEARCH_LAB).length;
    const oil = enumStruct(me, "A0ResourceExtractor").length;
    const generators = enumStruct(me, "A0PowerGenerator").length;
    let kind, sites;
    if (choice === 2 && labs < 5) {
        kind = "A0ResearchFacility";
        sites = [home];
    } else if (choice === 1) {
        kind = oil > generators * 4 ? "A0PowerGenerator" : "A0ResourceExtractor";
        sites = kind === "A0ResourceExtractor"
            ? enumFeature(ALL_PLAYERS, "OilResource").filter(p =>
                distance(home, p) <= 24 && !all.some(s => distance(s, p) <= 1))
            : [home];
    } else return;
    if (!isStructureAvailable(kind, me)) return;
    for (const d of idle.slice()) {
        for (const p of sites) {
            const site = kind === "A0ResourceExtractor" ? p : pickStructLocation(d, kind, p.x, p.y);
            if (!site || exposed(site) || !droidCanReach(d, site.x, site.y)) continue;
            if (orderDroidBuild(d, DORDER_BUILD, kind, site.x, site.y)) {
                assignedSite[d.id] = {x: site.x, y: site.y};
                spend(d);
                debug("NAV_BUILD@" + JSON.stringify({time: gameTime, id: d.id, kind, site}));
                break;
            }
        }
    }
}
function navDestination(d, step, p) {
    const a = navPlan();
    if (step === "rally") {
        const centerX = [6, 9, 12][a[0]];
        const radius = [1, 2, 3][a[1]];
        return {x: navClamp(centerX + (d.id % (2 * radius + 1)) - radius, 4, 14),
                y: rbY(28 + Math.floor(d.id / 6) % 5)};
    }
    if (distance(d, p) < 10 || a[2] === 1) return p;
    const lateral = a[2] === 0 ? -4 : 4;
    return {x: navClamp(Math.round((d.x + p.x) / 2 + lateral), 1, mapWidth - 2),
            y: navClamp(Math.round((d.y + p.y) / 2), 1, mapHeight - 2)};
}
function navIssue(d, step, p) {
    const destination = navDestination(d, step, p);
    const prev = orders[d.id];
    if (distance(d, p) < 2) return;
    if (prev && prev.target && prev.step === step && d.order === DORDER_MOVE &&
        distance(d, prev.target) > 3 && gameTime - prev.at < 16000) return;
    if (prev && prev.step === step && gameTime - prev.at < 4000) return;
    let target = destination;
    if (!droidCanReach(d, target.x, target.y)) target = p;
    if (!droidCanReach(d, target.x, target.y)) return;
    if (orderDroidLoc(d, DORDER_MOVE, target.x, target.y)) {
        orders[d.id] = {step, at: gameTime, target};
        if (!navProbe) {
            navProbe = {id: d.id, from: {x: d.x, y: d.y}, target};
            debug("NAV_ORDER@" + JSON.stringify({time: gameTime, id: d.id, step,
                from: navProbe.from, target, action: navAction}));
        }
    }
}
