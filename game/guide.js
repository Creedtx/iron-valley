// Build 0.83 and 0.84: the one sign the game shows for where to go. (0.83, a player's video: a small flat arrow at his feet, a round one at the edge of the screen and a brown one over
// the goal, three signs for one job. 0.83 made two of them, a strip of light on the ground and the round sign; 0.84, the player again: the strip is one too many, the sign says it all.)
//   the pin   one round sign with the job's picture. It stands over the goal; while the goal is off the screen it waits at the edge, where the walking way leaves the picture, its tip
//             turned along that way: round the wall, through the gate, over the bridge
// Never small print: no words. Red instead of blue for trouble only. What leads where is not decided here (objective, guideSpot, footWay, updateGuide in game.js)
export function makeGuide(D){
  const { THREE, scene, cam, groundY } = D, G = { COL:['#1f8fff'] };
  const tint = new THREE.Color(G.COL[0]); G.colour = c => { tint.set(c); };
  // a place to stand that has no ring of its own: a ring of light in the same colour (null: none)
  const spot = new THREE.Mesh(new THREE.RingGeometry(.52, .62, 48), new THREE.MeshBasicMaterial({ transparent:true, depthWrite:false, toneMapped:false, polygonOffset:true, polygonOffsetFactor:-2, polygonOffsetUnits:-8 })); spot.rotation.x = -Math.PI / 2; spot.renderOrder = 6; spot.visible = false; scene.add(spot); G.ring = spot;
  G.spot = (at, t) => { spot.visible = !!at; if (!at) return; const k = .5 + .5 * Math.sin(t * 3.4); spot.position.set(at[0], groundY(at[0], at[1]) + .04, at[1]); spot.scale.setScalar(1 + k * .06); spot.material.color.copy(tint); spot.material.opacity = .65 + k * .35; };
  /* ---------------------------------------------------------------- the pin */
  const el = D.pin, body = el && el.querySelector('.pb'), tip = el && el.querySelector('.pt'), pic = el && el.querySelector('.pi'), P = G.pin = { on:false, x:0, y:0, a:Math.PI / 2, ic:'', edge:false };
  // w: { x, y, a, edge } on the screen: the point the tip touches (over the goal) or the middle of the sign (at the edge), a: where the tip looks. ic: the picture. null: no pin
  G.pinAt = (w, ic, alert, dt) => { if (!el) return; if (!w) { if (P.on) { P.on = false; el.classList.remove('on'); } return; }
    const R = 30, x = w.edge ? w.x : w.x - Math.cos(w.a) * R, y = w.edge ? w.y : w.y - Math.sin(w.a) * R, jump = !P.on || Math.hypot(x - P.x, y - P.y) > 260, k = jump ? 1 : Math.min(1, dt * (w.edge || P.edge ? 10 : 24)), da = Math.atan2(Math.sin(w.a - P.a), Math.cos(w.a - P.a));
    P.x += (x - P.x) * k; P.y += (y - P.y) * k; P.a += da * (jump ? 1 : Math.min(1, dt * 12)); el.style.transform = `translate(${P.x.toFixed(1)}px,${P.y.toFixed(1)}px)`; tip.style.transform = `rotate(${P.a.toFixed(3)}rad)`;
    if (ic !== P.ic) { P.ic = ic; pic.innerHTML = D.icon(ic, 'currentColor', 2.3); } if (P.edge !== !!w.edge || jump) { P.edge = !!w.edge; el.classList.toggle('edge', P.edge); } if (P.alert !== !!alert) { P.alert = !!alert; el.classList.toggle('alert', P.alert); } if (!P.on) { P.on = true; el.hidden = false; void body.offsetWidth; el.classList.add('on'); } };
  return G;
}
