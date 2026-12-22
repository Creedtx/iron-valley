# Work in progress: Levels 11 and 12

Unreleased game code, kept here so that nothing is lost if the build machine goes away. Each file is a
difference against `game/` as it stands at build 0.60 (without `models.js`, which `tools/pack_viewer.py` makes).

    cp -r game game_x11 && zcat plans/wip/level11.patch.gz | patch -p1 -d game_x11
    cp -r game game_x12 && zcat plans/wip/level12.patch.gz | patch -p1 -d game_x12

`game_x*/` stays out of git. These files go when their level is released.
