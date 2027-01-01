// Clavier, souris et doigts. Tout finit dans lis() : { avance, tourne, tir }, et dans les gestes de camera (tourne, recule, vise).
const TOUCHES = { ArrowUp: 'av', KeyW: 'av', ArrowDown: 'ar', KeyS: 'ar', ArrowLeft: 'g', KeyA: 'g', ArrowRight: 'd', KeyD: 'd', Space: 'tir' };   // codes de position : ZQSD sur un clavier francais, WASD ailleurs
export function creeCommandes({ zone, manette, bouton, boutonTir, boutonVisee, camera, surLibere = () => {}, recommence = () => {} }) {
  const tenues = new Set(), doigts = new Map(), RAYON = 62; let stick = null, clic = false, tirs = 0, ecart = 0; const sens = () => .0022 * (camera.vise ? .35 : 1);
  const cache = () => { manette.style.display = 'none'; };
  const zero = () => { tenues.clear(); for (const d of doigts.values()) d.sur?.classList.remove('appuye'); doigts.clear(); stick = null; clic = false; tirs = 0; ecart = 0; camera.vise = false; boutonVisee.classList.remove('appuye'); cache(); };
  const on = (c, n, f, o) => c.addEventListener(n, f, o);
  on(window, 'keydown', e => { if (e.code === 'KeyR' && !e.ctrlKey && !e.metaKey && !e.altKey) { e.preventDefault(); if (!e.repeat) recommence(); return; } const t = TOUCHES[e.code]; if (!t || e.ctrlKey || e.metaKey || e.altKey) return; e.preventDefault(); if (t === 'tir' && !e.repeat) tirs = 1; tenues.add(e.code); });
  on(window, 'keyup', e => { tenues.delete(e.code); });
  on(window, 'blur', zero); on(window, 'pagehide', zero); on(document, 'visibilitychange', () => { if (document.hidden) zero(); }); on(window, 'contextmenu', e => e.preventDefault());
  // souris : le premier clic la capture, Echap la libere
  const prise = () => document.pointerLockElement === zone;
  on(zone, 'mousedown', e => { if (e.pointerType === 'touch') return; e.preventDefault(); if (!prise()) { try { zone.requestPointerLock?.()?.catch?.(() => {}); } catch {} return; } if (e.button === 0) { clic = true; tirs = 1; } if (e.button === 2) camera.vise = true; });
  on(window, 'mouseup', e => { if (e.button === 0) clic = false; if (e.button === 2) camera.vise = false; });
  on(window, 'mousemove', e => { if (prise()) camera.tourne(Math.max(-250, Math.min(250, e.movementX)) * sens(), Math.max(-250, Math.min(250, e.movementY)) * sens()); });
  on(document, 'pointerlockchange', () => { if (!prise()) { clic = false; camera.vise = false; } surLibere(!prise()); });
  on(zone, 'wheel', e => { e.preventDefault(); camera.recule(Math.exp(Math.max(-1, Math.min(1, e.deltaY / 100)) * .12)); }, { passive: false });
  // doigts : moitie gauche, la manette nait sous le pouce ; ailleurs, le doigt vise ; deux doigts a droite rapprochent ou eloignent
  const bouge = (d, x, y) => { let dx = x - d.x0, dy = y - d.y0; const l = Math.hypot(dx, dy); if (l > RAYON) { dx *= RAYON / l; dy *= RAYON / l; } bouton.style.transform = `translate(${dx}px,${dy}px)`; const u = dx / RAYON, v = -dy / RAYON, m = Math.hypot(u, v), k = m < .14 ? 0 : (Math.min(1, m) - .14) / .86 / m; let av = v * k, to = -u * k; if (Math.abs(to) < .12 * Math.abs(av)) to = 0; if (Math.abs(av) < .12 * Math.abs(to)) av = 0; stick = { av: borne(av * 1.12), to: borne(to * 1.12) }; }, borne = v => Math.max(-1, Math.min(1, v));
  const viseurs = () => [...doigts.values()].filter(d => d.role === 'vise'), pince = () => { const v = viseurs(); return v.length === 2 ? Math.hypot(v[0].x - v[1].x, v[0].y - v[1].y) : 0; };
  const pose = (e, role, sur) => { e.preventDefault(); try { sur.setPointerCapture(e.pointerId); } catch {} const d = { role, sur, x: e.clientX, y: e.clientY, x0: e.clientX, y0: e.clientY }; doigts.set(e.pointerId, d); ecart = pince(); return d; };
  on(zone, 'pointerdown', e => { if (e.pointerType === 'mouse') return; if (e.clientX < innerWidth * .45 && ![...doigts.values()].some(d => d.role === 'manette')) { const d = pose(e, 'manette', zone); manette.style.left = d.x0 + 'px'; manette.style.top = d.y0 + 'px'; manette.style.display = 'block'; bouge(d, d.x, d.y); } else pose(e, 'vise', zone); });
  on(boutonTir, 'pointerdown', e => { if (e.button) return; pose(e, 'tir', boutonTir); tirs = 1; boutonTir.classList.add('appuye'); });
  on(boutonVisee, 'pointerdown', e => { if (e.button) return; e.preventDefault(); camera.vise = !camera.vise; boutonVisee.classList.toggle('appuye', camera.vise); });
  on(window, 'pointermove', e => { const d = doigts.get(e.pointerId); if (!d) return; const dx = e.clientX - d.x, dy = e.clientY - d.y; d.x = e.clientX; d.y = e.clientY; if (d.role === 'manette') bouge(d, d.x, d.y); else { const p = pince(); if (d.role === 'vise' && p) { if (ecart > 10) camera.recule(ecart / Math.max(10, p)); ecart = p; } else camera.tourne(dx * sens() * 2.1, dy * sens() * 2.1); } });
  const leve = e => { const d = doigts.get(e.pointerId); if (!d) return; doigts.delete(e.pointerId); if (d.role === 'manette') { stick = null; cache(); } if (d.role === 'tir') boutonTir.classList.remove('appuye'); ecart = pince(); };
  for (const n of ['pointerup', 'pointercancel', 'lostpointercapture']) on(window, n, leve, true);
  for (const n of ['touchstart', 'touchmove', 'gesturestart', 'dblclick']) on(document, n, e => { if (e.cancelable && !e.target.closest?.('button,a')) e.preventDefault(); }, { passive: false });
  cache();
  const a = n => [...tenues].some(c => TOUCHES[c] === n) ? 1 : 0;
  return { zero, lis() { const tir = !!tirs || clic || !!a('tir') || [...doigts.values()].some(d => d.role === 'tir'); tirs = 0; return stick ? { avance: stick.av, tourne: stick.to, tir } : { avance: a('av') - a('ar'), tourne: a('g') - a('d'), tir }; }, get doigts() { return doigts.size; }, get tient() { return viseurs().length > 0; } };
}
