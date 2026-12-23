// Catches names used but never defined (the generator-card freeze in build 0.9 was one of these).
import globals from './tools/node_modules/globals/index.js';
export default [{ files:['game/game.js', 'game/sitekit.js', 'game/valley.js', 'game/level13.js', 'game/cards13.js', 'game/level14.js', 'game/cards14.js', 'game/level15.js', 'game/hill15.js', 'game/cards15.js', 'game/valley15.js', 'game/research15.js'], languageOptions:{ ecmaVersion:2022, sourceType:'module', globals:{ ...globals.browser, __PLAYABLES__:'readonly' } },
  rules:{ 'no-undef':'error', 'no-unused-vars':'off', 'no-dupe-keys':'error', 'no-unreachable':'error', 'no-const-assign':'error', 'no-redeclare':'error', 'no-self-assign':'error', 'use-isnan':'error', 'valid-typeof':'error' } }];
