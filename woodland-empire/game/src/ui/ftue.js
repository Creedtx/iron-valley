// First-time user experience (bible Ch. 17). A small state machine over the game state: each step
// has a mentor line, an optional world target (gold ring + pointer) and a completion test.
import { plotView, pileTotal } from '../sim/sim.js';
import { stageOf } from '../sim/world.js';

export const FTUE_STEPS = ['intro', 'plantFirst', 'plantRow', 'water', 'harvestOld', 'carry', 'sell', 'card', 'trolley', 'free'];

export class Ftue {
  constructor(world, telemetry) {
    this.world = world;
    this.telemetry = telemetry;
    this.stepStart = 0;
  }
  step(state) { return state.flags.ftue || 'intro'; }
  queuedPlants(state) { return state.queue.filter((j) => j.k === 'plant').length + (state.owner.job?.k === 'plant' ? 1 : 0); }

  /** Returns { key, line, target?, highlight? } for the current step, advancing when a step is done. */
  update(state, now, setStep) {
    const w = this.world;
    let step = this.step(state);
    if (!this.stepStart) this.stepStart = now;
    const elapsed = now - this.stepStart;
    const next = () => {
      const i = FTUE_STEPS.indexOf(step);
      step = FTUE_STEPS[Math.min(FTUE_STEPS.length - 1, i + 1)];
      this.stepStart = now;
      setStep(step);
      this.telemetry?.track('ftue_step', { step_id: step, seconds_since_start: Math.round(state.tick / 10) });
    };
    const emptyPlot = () => w.plots.find((p) => plotView(w, state, p.id).state === 'empty' && !state.queue.some((j) => j.plot === p.id));
    const youngPlot = () => w.plots.find((p) => { const s = state.plots[p.id]; return s.sp && stageOf(w, s.prog) === 'young' && s.wStage !== 'young'; });
    switch (step) {
      case 'intro': if (elapsed > 4) next(); break;
      case 'plantFirst': if (state.stats.planted + this.queuedPlants(state) >= 2) next(); break;
      case 'plantRow': if (state.stats.planted + this.queuedPlants(state) >= 12 || elapsed > 40) next(); break;
      case 'water': if (state.stats.watered > 0 || state.queue.some((j) => j.k === 'water') || elapsed > 30) next(); break;
      case 'harvestOld': if (state.oldTree.state !== 'mature' || state.queue.some((j) => j.k === 'harvest_old') || state.owner.job?.k === 'harvest_old') next(); break;
      case 'carry': if (pileTotal(state) > 0 || state.stats.sold > 0) next(); break;
      case 'sell': if (state.stats.sold > 0) next(); break;
      case 'card': if (elapsed > 6) next(); break;
      case 'trolley': if (state.owned.hand_trolley || elapsed > 45) next(); break;
      default: break;
    }
    const m = w.map;
    switch (step) {
      case 'intro': return { key: 'ftue.intro' };
      case 'plantFirst': { const p = emptyPlot(); return { key: 'ftue.plantFirst', target: p && { x: p.x, z: p.z } }; }
      case 'plantRow': return { key: 'ftue.plantRow', highlight: 'plantRow' };
      case 'water': { const p = youngPlot(); return p ? { key: 'ftue.water', target: { x: p.x, z: p.z } } : { key: 'ftue.plantRow', highlight: 'plantRow', wait: true }; }
      case 'harvestOld': return { key: 'ftue.harvestOld', target: { x: m.old_tree.pos[0], z: m.old_tree.pos[1] } };
      case 'carry': return { key: 'ftue.carry', target: { x: m.log_pile.pos[0], z: m.log_pile.pos[1] } };
      case 'sell': return state.buyer.state === 'present' ? { key: 'ftue.sell', target: { x: m.buyer_spot.pos[0], z: m.buyer_spot.pos[1] } } : { key: 'ftue.carry' };
      case 'card': return { key: 'ftue.card', highlight: 'objective' };
      case 'trolley': return state.stats.planted >= 12 && state.cash >= 40 ? { key: 'ftue.trolley', highlight: 'shop' } : { key: 'ftue.free', quiet: true };
      default: return null;
    }
  }
}
