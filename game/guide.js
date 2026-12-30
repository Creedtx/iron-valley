// Build 0.83 and 0.84: the one sign the game shows for where to go. (0.83, a player's video: a small flat arrow at his feet, a round one at the edge of the screen and a brown one over
// the goal, three signs for one job. 0.83 made two of them, a strip of light on the ground and the round sign; 0.84, the player again: the strip is one too many, the sign says it all.)
//   the pin   one round sign with the job's picture. It stands over the goal; while the goal is off the screen it waits at the edge, where the walking way leaves the picture, its tip
//             turned along that way: round the wall, through the gate, over the bridge
// Never small print: no words. Red instead of blue for trouble only. What leads where is not decided here (objective, guideSpot, footWay, updateGuide in game.js)
export function makeGuide(D){
  const G = {};   // (its colours, blue and red: #pin in index.html)
  // (0.85: nothing lies on the ground any more, no strip and no ring. The tip of the sign touches the very place)
  /* ---------------------------------------------------------------- the pin */
  const el = D.pin, body = el && el.querySelector('.pb'), tip = el && el.querySelector('.pt'), pic = el && el.querySelector('.pi'), P = G.pin = { on:false, x:0, y:0, a:Math.PI / 2, ic:'', edge:false };
  // w.f (0..1): the job he is at right now, and how far it has come: the sign over his head fills up round its rim
  // w: { x, y, a, edge } on the screen: the point the tip touches (over the goal) or the middle of the sign (at the edge), a: where the tip looks. ic: the picture. null: no pin
  G.pinAt = (w, ic, alert, dt) => { if (!el) return; if (!w) { if (P.on) { P.on = false; el.classList.remove('on'); } return; }
    const R = 30, x = w.edge ? w.x : w.x - Math.cos(w.a) * R, y = w.edge ? w.y : w.y - Math.sin(w.a) * R, jump = !P.on || Math.hypot(x - P.x, y - P.y) > 260, k = jump ? 1 : Math.min(1, dt * (w.edge || P.edge ? 10 : 24)), da = Math.atan2(Math.sin(w.a - P.a), Math.cos(w.a - P.a));
    P.x += (x - P.x) * k; P.y += (y - P.y) * k; P.a += da * (jump ? 1 : Math.min(1, dt * 12)); el.style.transform = `translate(${P.x.toFixed(1)}px,${P.y.toFixed(1)}px)`; tip.style.transform = `rotate(${P.a.toFixed(3)}rad)`;
    if (ic !== P.ic) { P.ic = ic; pic.innerHTML = D.icon(ic, 'currentColor', 2.3); } if (P.edge !== !!w.edge || jump) { P.edge = !!w.edge; el.classList.toggle('edge', P.edge); } if (P.hold !== (w.f !== undefined)) { P.hold = w.f !== undefined; el.classList.toggle('hold', P.hold); } if (P.hold) el.style.setProperty('--f', w.f.toFixed(3)); if (P.alert !== !!alert) { P.alert = !!alert; el.classList.toggle('alert', P.alert); } if (!P.on) { P.on = true; el.hidden = false; void body.offsetWidth; el.classList.add('on'); } };
  return G;
}
