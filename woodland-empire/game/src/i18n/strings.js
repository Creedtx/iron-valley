// String tables (bible Ch. 28). Keys are stable ids; {name} placeholders are filled by t().
// Urdu and Hindi are first drafts and MUST be reviewed by native speakers before release.
export const LANGS = {
  en: { name: 'English', dir: 'ltr' },
  ur: { name: 'اردو', dir: 'rtl' },
  hi: { name: 'हिन्दी', dir: 'ltr' },
};

export const STRINGS = {
  en: {
    'loading.tip': 'Badshah is having breakfast…',
    'level.1.name': 'The First Woodlot',
    'loading.title': 'Woodland Empire',
    'hud.cash': 'Cash',
    'hud.perMin': '{v} / min',
    'hud.level': 'Level {n} · {name}',
    'hud.target': 'Profit {v} of {target}',
    'hud.day': 'Day {d} · {season}',
    'season.spring': 'Spring', 'season.summer': 'Summer', 'season.autumn': 'Autumn', 'season.winter': 'Winter',
    'btn.shop': 'Shop', 'btn.sell': 'Sell logs', 'btn.plantRow': 'Plant row', 'btn.cancel': 'Stop', 'btn.settings': 'Settings',
    'btn.close': 'Close', 'btn.showMe': 'Show me', 'btn.buy': 'Buy', 'btn.owned': 'Owned', 'btn.keepPlaying': 'Keep playing',
    'btn.sellOne': 'Sell 1', 'btn.sellAll': 'Sell all ({n})', 'btn.reset': 'Start over', 'btn.confirmReset': 'Yes, start over',
    'obj.plant': 'Plant {n} poplar seedlings', 'obj.water': 'Water a young tree (optional)', 'obj.harvest': 'Harvest {n} mature trees',
    'obj.sell': 'Sell {n} log bundles to Bilal', 'obj.expand': 'Buy the hand trolley and the second tree row',
    'obj.final': 'Earn {n} C net profit', 'obj.progress': '{p} / {t}', 'obj.done': 'Done!',
    'shop.title': 'Shop', 'shop.seedling': 'Poplar seedling', 'shop.seedlingDesc': 'Tap an empty plot to plant one. {c} C each.',
    'shop.hand_trolley': 'Hand trolley', 'shop.hand_trolleyDesc': 'Carry {n} log bundles at once instead of 2.',
    'shop.row2': 'Second tree row', 'shop.row2Desc': '6 more plots next to the first rows.',
    'shop.payback': 'Pays back in about {m} min',
    'sell.title': 'Bilal, village buyer', 'sell.body': 'Your log pile: {n} bundles. Bilal pays {p} C each.', 'sell.empty': 'No logs on the pile yet.',
    'plot.ready': 'Ready in {t}', 'plot.locked': 'Buy the second row in the Shop to plant here.',
    'toast.noCash': 'Not enough cash', 'toast.queued': 'Added to your jobs', 'toast.saved': 'Saved', 'toast.saveError': 'Could not save. Your progress is kept in this session.',
    'toast.sold': 'Sold {n} for {v} C', 'toast.bought': 'Bought: {item}', 'toast.objective': 'Milestone complete!', 'toast.alreadyQueued': 'Already on your list',
    'toast.noBuyer': 'Bilal comes by once there are logs on the pile', 'toast.alreadyWatered': 'Already watered', 'toast.notMature': 'Not ready yet',
    'mentor.name': 'Ustad Karim',
    'ftue.intro': 'Welcome home! Let\'s bring this old plot back to life.',
    'ftue.plantFirst': 'Tap an empty plot to plant a poplar seedling.',
    'ftue.plantRow': 'Good! Use “Plant row” to plant the rest.',
    'ftue.water': 'Young trees grow faster with water. Tap one to water it.',
    'ftue.harvestOld': 'Grandmother\'s old poplar is ready. Tap it to cut it down.',
    'ftue.carry': 'You carry the logs to the pile by the shed.',
    'ftue.sell': 'Bilal is at the gate. Tap him to sell your logs.',
    'ftue.card': 'Your next goal is always on this card.',
    'ftue.trolley': 'A hand trolley would save you trips. Find it in the Shop.',
    'ftue.free': 'Plant, harvest, sell. Grow the woodlot!',
    'mentor.l1': 'Every big tree was a seedling someone believed in.',
    'complete.title': 'Level {n} complete!', 'complete.subtitle': '{name}',
    'complete.earned': 'Net profit', 'complete.planted': 'Trees planted', 'complete.harvested': 'Trees harvested', 'complete.sold': 'Bundles sold', 'complete.time': 'Time',
    'complete.next': 'Next: Level 2 · Village Timber Trader (coming in the next build)',
    'settings.title': 'Settings', 'settings.language': 'Language', 'settings.sfx': 'Sound effects', 'settings.text': 'Text size',
    'settings.motion': 'Reduce motion', 'settings.contrast': 'High contrast', 'settings.on': 'On', 'settings.off': 'Off',
    'settings.resetWarn': 'This deletes your woodlot and starts Level 1 again.',
    'a11y.canvas': 'Woodland Empire game view. Use the buttons below or the keyboard: arrows to move, Tab to cycle targets, Enter to act.',
    'target.plot': 'Plot {n}', 'target.oldTree': 'Old poplar', 'target.buyer': 'Bilal', 'target.pile': 'Log pile', 'target.crate': 'Seedling crate',
    'time.ms': '{m}m {s}s', 'time.s': '{s}s',
  },
  ur: {
    'loading.tip': 'بادشاہ ناشتہ کر رہا ہے…',
    'level.1.name': 'پہلا باغ',
    'loading.title': 'ووڈلینڈ ایمپائر',
    'hud.cash': 'نقدی', 'hud.perMin': '{v} / منٹ', 'hud.level': 'لیول {n} · {name}', 'hud.target': 'منافع {v} از {target}', 'hud.day': 'دن {d} · {season}',
    'season.spring': 'بہار', 'season.summer': 'گرمی', 'season.autumn': 'خزاں', 'season.winter': 'سردی',
    'btn.shop': 'دکان', 'btn.sell': 'لکڑی بیچیں', 'btn.plantRow': 'پوری قطار لگائیں', 'btn.cancel': 'روکیں', 'btn.settings': 'ترتیبات',
    'btn.close': 'بند کریں', 'btn.showMe': 'دکھائیں', 'btn.buy': 'خریدیں', 'btn.owned': 'آپ کا ہے', 'btn.keepPlaying': 'کھیلتے رہیں',
    'btn.sellOne': '1 بیچیں', 'btn.sellAll': 'سب بیچیں ({n})', 'btn.reset': 'نئے سرے سے', 'btn.confirmReset': 'ہاں، نئے سرے سے',
    'obj.plant': '{n} پاپلر کے پودے لگائیں', 'obj.water': 'ایک جوان درخت کو پانی دیں (اختیاری)', 'obj.harvest': '{n} تیار درخت کاٹیں',
    'obj.sell': 'بلال کو {n} لکڑی کے گٹھے بیچیں', 'obj.expand': 'ہاتھ گاڑی اور درختوں کی دوسری قطار خریدیں',
    'obj.final': '{n} C خالص منافع کمائیں', 'obj.progress': '{p} / {t}', 'obj.done': 'مکمل!',
    'shop.title': 'دکان', 'shop.seedling': 'پاپلر کا پودا', 'shop.seedlingDesc': 'خالی کیاری پر ٹیپ کر کے لگائیں۔ ہر ایک {c} C۔',
    'shop.hand_trolley': 'ہاتھ گاڑی', 'shop.hand_trolleyDesc': 'ایک بار میں 2 کی بجائے {n} گٹھے اٹھائیں۔',
    'shop.row2': 'درختوں کی دوسری قطار', 'shop.row2Desc': 'پہلی قطاروں کے ساتھ 6 مزید کیاریاں۔', 'shop.payback': 'تقریباً {m} منٹ میں قیمت پوری',
    'sell.title': 'بلال، گاؤں کا خریدار', 'sell.body': 'آپ کا ڈھیر: {n} گٹھے۔ بلال ہر ایک کے {p} C دیتا ہے۔', 'sell.empty': 'ابھی ڈھیر پر لکڑی نہیں۔',
    'plot.ready': '{t} میں تیار', 'plot.locked': 'یہاں لگانے کے لیے دکان سے دوسری قطار خریدیں۔',
    'toast.noCash': 'نقدی کم ہے', 'toast.queued': 'کاموں میں شامل', 'toast.saved': 'محفوظ', 'toast.saveError': 'محفوظ نہیں ہو سکا۔ اس سیشن میں پیش رفت باقی ہے۔',
    'toast.sold': '{n} بیچے، {v} C ملے', 'toast.bought': 'خریدا: {item}', 'toast.objective': 'سنگِ میل مکمل!', 'toast.alreadyQueued': 'پہلے سے فہرست میں ہے',
    'toast.noBuyer': 'ڈھیر پر لکڑی ہو تو بلال آ جاتا ہے', 'toast.alreadyWatered': 'پانی دیا جا چکا', 'toast.notMature': 'ابھی تیار نہیں',
    'mentor.name': 'استاد کریم',
    'ftue.intro': 'گھر میں خوش آمدید! آئیں اس پرانی زمین کو پھر سے ہرا کریں۔',
    'ftue.plantFirst': 'خالی کیاری پر ٹیپ کر کے پاپلر کا پودا لگائیں۔',
    'ftue.plantRow': 'شاباش! باقی کے لیے "پوری قطار لگائیں" دبائیں۔',
    'ftue.water': 'پانی سے جوان درخت جلدی بڑھتے ہیں۔ ایک پر ٹیپ کریں۔',
    'ftue.harvestOld': 'دادی کا پرانا پاپلر تیار ہے۔ اسے کاٹنے کے لیے ٹیپ کریں۔',
    'ftue.carry': 'آپ لکڑی اٹھا کر شیڈ کے پاس ڈھیر پر رکھتے ہیں۔',
    'ftue.sell': 'بلال دروازے پر ہے۔ لکڑی بیچنے کے لیے اس پر ٹیپ کریں۔',
    'ftue.card': 'آپ کا اگلا ہدف ہمیشہ اس کارڈ پر ہوتا ہے۔',
    'ftue.trolley': 'ہاتھ گاڑی سے چکر بچیں گے۔ دکان میں دیکھیں۔',
    'ftue.free': 'لگائیں، کاٹیں، بیچیں۔ باغ بڑھائیں!',
    'mentor.l1': 'ہر بڑا درخت کبھی ایک پودا تھا جس پر کسی نے بھروسا کیا۔',
    'complete.title': 'لیول {n} مکمل!', 'complete.subtitle': '{name}',
    'complete.earned': 'خالص منافع', 'complete.planted': 'لگائے گئے درخت', 'complete.harvested': 'کاٹے گئے درخت', 'complete.sold': 'بیچے گئے گٹھے', 'complete.time': 'وقت',
    'complete.next': 'اگلا: لیول 2 · گاؤں کا لکڑی تاجر (اگلے ورژن میں)',
    'settings.title': 'ترتیبات', 'settings.language': 'زبان', 'settings.sfx': 'آوازیں', 'settings.text': 'متن کا سائز',
    'settings.motion': 'کم حرکت', 'settings.contrast': 'زیادہ کنٹراسٹ', 'settings.on': 'آن', 'settings.off': 'آف',
    'settings.resetWarn': 'یہ آپ کا باغ مٹا کر لیول 1 دوبارہ شروع کرے گا۔',
    'a11y.canvas': 'ووڈلینڈ ایمپائر کا منظر۔ نیچے کے بٹن یا کی بورڈ استعمال کریں۔',
    'target.plot': 'کیاری {n}', 'target.oldTree': 'پرانا پاپلر', 'target.buyer': 'بلال', 'target.pile': 'لکڑی کا ڈھیر', 'target.crate': 'پودوں کا ٹوکرا',
    'time.ms': '{m} منٹ {s} سیکنڈ', 'time.s': '{s} سیکنڈ',
  },
  hi: {
    'loading.tip': 'बादशाह नाश्ता कर रहा है…',
    'level.1.name': 'पहला बाग़',
    'loading.title': 'वुडलैंड एम्पायर',
    'hud.cash': 'नकद', 'hud.perMin': '{v} / मिनट', 'hud.level': 'लेवल {n} · {name}', 'hud.target': 'मुनाफ़ा {v} / {target}', 'hud.day': 'दिन {d} · {season}',
    'season.spring': 'वसंत', 'season.summer': 'गर्मी', 'season.autumn': 'पतझड़', 'season.winter': 'सर्दी',
    'btn.shop': 'दुकान', 'btn.sell': 'लकड़ी बेचें', 'btn.plantRow': 'पूरी कतार लगाएँ', 'btn.cancel': 'रोकें', 'btn.settings': 'सेटिंग्स',
    'btn.close': 'बंद करें', 'btn.showMe': 'दिखाएँ', 'btn.buy': 'खरीदें', 'btn.owned': 'आपका है', 'btn.keepPlaying': 'खेलते रहें',
    'btn.sellOne': '1 बेचें', 'btn.sellAll': 'सब बेचें ({n})', 'btn.reset': 'फिर से शुरू', 'btn.confirmReset': 'हाँ, फिर से शुरू',
    'obj.plant': '{n} पॉपलर के पौधे लगाएँ', 'obj.water': 'एक युवा पेड़ को पानी दें (वैकल्पिक)', 'obj.harvest': '{n} तैयार पेड़ काटें',
    'obj.sell': 'बिलाल को {n} लकड़ी के गट्ठर बेचें', 'obj.expand': 'हाथ ठेला और पेड़ों की दूसरी कतार खरीदें',
    'obj.final': '{n} C शुद्ध मुनाफ़ा कमाएँ', 'obj.progress': '{p} / {t}', 'obj.done': 'पूरा!',
    'shop.title': 'दुकान', 'shop.seedling': 'पॉपलर का पौधा', 'shop.seedlingDesc': 'खाली क्यारी पर टैप करके लगाएँ। हर एक {c} C।',
    'shop.hand_trolley': 'हाथ ठेला', 'shop.hand_trolleyDesc': 'एक बार में 2 की जगह {n} गट्ठर उठाएँ।',
    'shop.row2': 'पेड़ों की दूसरी कतार', 'shop.row2Desc': 'पहली कतारों के पास 6 और क्यारियाँ।', 'shop.payback': 'लगभग {m} मिनट में कीमत वसूल',
    'sell.title': 'बिलाल, गाँव का खरीदार', 'sell.body': 'आपका ढेर: {n} गट्ठर। बिलाल हर एक के {p} C देता है।', 'sell.empty': 'ढेर पर अभी लकड़ी नहीं है।',
    'plot.ready': '{t} में तैयार', 'plot.locked': 'यहाँ लगाने के लिए दुकान से दूसरी कतार खरीदें।',
    'toast.noCash': 'नकद कम है', 'toast.queued': 'कामों में जोड़ा', 'toast.saved': 'सहेजा गया', 'toast.saveError': 'सहेजा नहीं जा सका। इस सत्र में प्रगति बनी है।',
    'toast.sold': '{n} बेचे, {v} C मिले', 'toast.bought': 'खरीदा: {item}', 'toast.objective': 'पड़ाव पूरा!', 'toast.alreadyQueued': 'पहले से सूची में है',
    'toast.noBuyer': 'ढेर पर लकड़ी होते ही बिलाल आ जाता है', 'toast.alreadyWatered': 'पानी दिया जा चुका', 'toast.notMature': 'अभी तैयार नहीं',
    'mentor.name': 'उस्ताद करीम',
    'ftue.intro': 'घर में स्वागत है! आइए इस पुरानी ज़मीन को फिर से हरा करें।',
    'ftue.plantFirst': 'खाली क्यारी पर टैप करके पॉपलर का पौधा लगाएँ।',
    'ftue.plantRow': 'शाबाश! बाकी के लिए "पूरी कतार लगाएँ" दबाएँ।',
    'ftue.water': 'पानी से युवा पेड़ जल्दी बढ़ते हैं। किसी एक पर टैप करें।',
    'ftue.harvestOld': 'दादी का पुराना पॉपलर तैयार है। उसे काटने के लिए टैप करें।',
    'ftue.carry': 'आप लकड़ी उठाकर शेड के पास ढेर पर रखते हैं।',
    'ftue.sell': 'बिलाल गेट पर है। लकड़ी बेचने के लिए उस पर टैप करें।',
    'ftue.card': 'आपका अगला लक्ष्य हमेशा इस कार्ड पर होता है।',
    'ftue.trolley': 'हाथ ठेले से चक्कर बचेंगे। दुकान में देखें।',
    'ftue.free': 'लगाएँ, काटें, बेचें। बाग़ बढ़ाएँ!',
    'mentor.l1': 'हर बड़ा पेड़ कभी एक पौधा था जिस पर किसी ने भरोसा किया।',
    'complete.title': 'लेवल {n} पूरा!', 'complete.subtitle': '{name}',
    'complete.earned': 'शुद्ध मुनाफ़ा', 'complete.planted': 'लगाए गए पेड़', 'complete.harvested': 'काटे गए पेड़', 'complete.sold': 'बेचे गए गट्ठर', 'complete.time': 'समय',
    'complete.next': 'अगला: लेवल 2 · गाँव का लकड़ी व्यापारी (अगले संस्करण में)',
    'settings.title': 'सेटिंग्स', 'settings.language': 'भाषा', 'settings.sfx': 'ध्वनि प्रभाव', 'settings.text': 'अक्षर का आकार',
    'settings.motion': 'कम हलचल', 'settings.contrast': 'उच्च कंट्रास्ट', 'settings.on': 'चालू', 'settings.off': 'बंद',
    'settings.resetWarn': 'इससे आपका बाग़ मिट जाएगा और लेवल 1 फिर से शुरू होगा।',
    'a11y.canvas': 'वुडलैंड एम्पायर का दृश्य। नीचे के बटन या कीबोर्ड का उपयोग करें।',
    'target.plot': 'क्यारी {n}', 'target.oldTree': 'पुराना पॉपलर', 'target.buyer': 'बिलाल', 'target.pile': 'लकड़ी का ढेर', 'target.crate': 'पौधों की टोकरी',
    'time.ms': '{m} मि {s} से', 'time.s': '{s} से',
  },
};

let lang = 'en';
export function setLang(l) { lang = STRINGS[l] ? l : 'en'; return lang; }
export function getLang() { return lang; }
export function t(key, vars = {}) {
  const s = STRINGS[lang][key] ?? STRINGS.en[key] ?? key;
  return s.replace(/\{(\w+)\}/g, (_, k) => (vars[k] !== undefined ? vars[k] : `{${k}}`));
}
export function fmtNum(n) {
  const loc = { en: 'en-US', ur: 'ur-PK', hi: 'hi-IN' }[lang];
  if (Math.abs(n) >= 10000) return new Intl.NumberFormat(loc, { notation: 'compact', maximumFractionDigits: 2 }).format(n);
  return new Intl.NumberFormat(loc).format(Math.round(n));
}
export function fmtTime(sec) {
  sec = Math.max(0, Math.ceil(sec));
  const m = Math.floor(sec / 60), s = sec % 60;
  return m ? t('time.ms', { m, s }) : t('time.s', { s });
}
/** Map a platform language tag (e.g. "ur-PK") to a supported language. */
export function pickLang(tag) {
  const base = String(tag || 'en').toLowerCase().split(/[-_]/)[0];
  return STRINGS[base] ? base : 'en';
}
