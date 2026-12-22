# Work in progress: Level 12

Unreleased game code, kept here so that nothing is lost if the build machine goes away: a difference against `game/`
as it stands at build 0.61 (without `models.js`, which `tools/pack_viewer.py` makes once depot_hd, crane_hd and loco_hd
are on its list).

    cp -r game game_x12 && zcat plans/wip/level12.patch.gz | patch -p1 -d game_x12

`game_x*/` stays out of git. This folder goes when Level 12 is released.
