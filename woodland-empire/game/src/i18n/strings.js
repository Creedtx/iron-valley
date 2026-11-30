// Player-facing text (English only). Keys are stable ids and {name} placeholders are filled by t(),
// so a language could be added later without touching game code; the launch build is English.
export const STRINGS = {
  'loading.tip': 'Badshah is having breakfast…',
  'level.1.name': 'The First Woodlot',
  'hud.cash': 'Cash',
  'hud.perMin': '{v} / min',
  'hud.level': 'Level {n} · {name}',
  'hud.target': 'Profit {v} of {target}',
  'hud.day': 'Day {d} · {season}',
  'hud.pile': 'Log pile {kg}',
  'season.spring': 'Spring', 'season.summer': 'Summer', 'season.autumn': 'Autumn', 'season.winter': 'Winter',
  'btn.shop': 'Shop', 'btn.sell': 'Sell logs', 'btn.plantRow': 'Plant row', 'btn.cancel': 'Stop', 'btn.settings': 'Settings',
  'btn.close': 'Close', 'btn.showMe': 'Show me', 'btn.buy': 'Buy', 'btn.owned': 'Owned', 'btn.keepPlaying': 'Keep playing',
  'btn.sellOne': 'Sell 1 bundle', 'btn.sellAll': 'Sell all ({kg})', 'btn.reset': 'Start over', 'btn.confirmReset': 'Yes, start over',
  'obj.plant': 'Plant {n} poplar seedlings', 'obj.water': 'Water a young tree (optional)', 'obj.harvest': 'Harvest {n} mature trees',
  'obj.sell': 'Sell {n} kg of logs to Bilal', 'obj.expand': 'Buy the hand trolley and the second tree row',
  'obj.final': 'Earn {money} net profit', 'obj.progress': '{p} / {t}', 'obj.done': 'Done!',
  'shop.title': 'Shop', 'shop.seedling': 'Poplar seedling', 'shop.seedlingDesc': 'Tap an empty plot to plant one. {c} each.',
  'shop.hand_trolley': 'Hand trolley', 'shop.hand_trolleyDesc': 'Carry {n} log bundles at once instead of 2.',
  'shop.row2': 'Second tree row', 'shop.row2Desc': '6 more plots next to the first rows.',
  'sell.title': 'Bilal, village buyer',
  'sell.body': 'Your log pile: {n} bundles, {kg} on the scale. Bilal pays {price} per kg.',
  'sell.total': 'Selling everything pays {money}.',
  'sell.empty': 'No logs on the pile yet.',
  'plot.ready': 'Ready in {t}', 'plot.locked': 'Buy the second row in the Shop to plant here.',
  'toast.noCash': 'Not enough cash', 'toast.saved': 'Saved', 'toast.saveError': 'Could not save. Your progress is kept in this session.',
  'toast.sold': 'Sold {kg} × {price}/kg = {money}', 'toast.bought': 'Bought: {item}', 'toast.objective': 'Milestone complete!', 'toast.alreadyQueued': 'Already on your list',
  'toast.noBuyer': 'Bilal comes by once there are logs on the pile', 'toast.alreadyWatered': 'Already watered', 'toast.notMature': 'Not ready yet',
  'mentor.name': 'Ustad Karim',
  'ftue.intro': 'Welcome home! Let\'s bring this old plot back to life.',
  'ftue.plantFirst': 'Tap an empty plot to plant a poplar seedling.',
  'ftue.plantRow': 'Good! Use “Plant row” to plant the rest.',
  'ftue.water': 'Young trees grow faster with water. Tap one to water it.',
  'ftue.harvestOld': 'Grandmother\'s old poplar is ready. Tap it to cut it down.',
  'ftue.carry': 'You carry the logs to the pile by the shed.',
  'ftue.sell': 'Bilal is at the gate with his scale. Tap him to sell your logs by weight.',
  'ftue.card': 'Your next goal is always on this card.',
  'ftue.trolley': 'A hand trolley would save you trips. Find it in the Shop.',
  'ftue.free': 'Plant, harvest, sell. Grow the woodlot!',
  'mentor.l1': 'Every big tree was a seedling someone believed in.',
  'complete.title': 'Level {n} complete!',
  'complete.earned': 'Net profit', 'complete.planted': 'Trees planted', 'complete.harvested': 'Trees harvested', 'complete.sold': 'Logs sold', 'complete.time': 'Time',
  'complete.next': 'Next: Level 2 · Village Timber Trader (coming in the next build)',
  'settings.title': 'Settings', 'settings.sfx': 'Sound effects', 'settings.text': 'Text size', 'settings.quality': 'Graphics',
  'settings.motion': 'Reduce motion', 'settings.contrast': 'High contrast', 'settings.on': 'On', 'settings.off': 'Off',
  'quality.auto': 'Auto', 'quality.low': 'Low', 'quality.medium': 'Medium', 'quality.high': 'High',
  'settings.resetWarn': 'This deletes your woodlot and starts Level 1 again.',
  'a11y.canvas': 'Woodland Empire game view. Use the buttons below or the keyboard: arrows to move, Tab to cycle targets, Enter to act.',
  'target.plot': 'Plot {n}', 'target.oldTree': 'Old poplar', 'target.buyer': 'Bilal', 'target.pile': 'Log pile', 'target.crate': 'Seedling crate',
  'time.ms': '{m}m {s}s', 'time.s': '{s}s',
};

export function t(key, vars = {}) {
  const s = STRINGS[key] ?? key;
  return s.replace(/\{(\w+)\}/g, (_, k) => (vars[k] !== undefined ? vars[k] : `{${k}}`));
}
const NUM = new Intl.NumberFormat('en-US');
const COMPACT = new Intl.NumberFormat('en-US', { notation: 'compact', maximumFractionDigits: 2 });
export function fmtNum(n) { return Math.abs(n) >= 10000 ? COMPACT.format(n) : NUM.format(Math.round(n)); }
/** US dollars: whole dollars normally, cents when the amount has them; compact from $10K. */
export function fmtMoney(n) {
  const neg = n < 0 ? '-' : '';
  const a = Math.abs(n);
  if (a >= 10000) return `${neg}$${COMPACT.format(a)}`;
  const cents = Math.round(a * 100) % 100 !== 0;
  return `${neg}$${a.toLocaleString('en-US', { minimumFractionDigits: cents ? 2 : 0, maximumFractionDigits: 2 })}`;
}
/** Price per kg, e.g. $0.06 or $0.071. */
export function fmtPerKg(n) { return `$${n.toLocaleString('en-US', { minimumFractionDigits: 2, maximumFractionDigits: 3 })}`; }
/** Weight: kg below one tonne, then tonnes. */
export function fmtKg(kg) { return kg >= 1000 ? `${(kg / 1000).toLocaleString('en-US', { maximumFractionDigits: 2 })} t` : `${NUM.format(Math.round(kg))} kg`; }
export function fmtTime(sec) {
  sec = Math.max(0, Math.ceil(sec));
  const m = Math.floor(sec / 60), s = sec % 60;
  return m ? t('time.ms', { m, s }) : t('time.s', { s });
}
