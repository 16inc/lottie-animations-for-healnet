# Dribbble shots: misty and waddle

Two 4:3, 60 fps, looping shots of the sites running on a desk in 3D.

- `capture/` plays each site on a hand-wound clock and saves every frame (`node rec.cjs <site> <out> <from> <to> 1 <canvas ratio> <dpr>`).
- `blender/` builds the two desks (`python3 misty.py W out.exr 2400 1800 96 beauty`), with every light and every part of the screen in its own layer.
- `comp/` cleans the renders (`prep.py`), lays the site on the screen, lets the picture light the room, moves the camera (`edit_*.py`) and adds the sound (`sound.py`).

The sites, their models and artwork, the sound packs and the fonts are not in this repository.
