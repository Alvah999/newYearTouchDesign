# New Year Particles: beginner guide

**Concept:** snow falls quietly. An open hand gathers it into a spinning ball of golden light. A fist bursts it into a firework.

## Try it in the browser first

Online: <https://alvah999.github.io/newYearTouchDesign/>. Or run it on your own computer:

1. In a terminal in this folder, run `node serve.js`.
2. Open <http://localhost:8127> in Chrome or Edge.
3. Click **Turn on camera** and allow access.
4. Hold one hand up, 50-100 cm from the camera, in good light.

The page needs internet to load the hand tracker. Your video is processed on your computer and is not uploaded. Without a camera, move the mouse and hold the button for fireworks.

## Step 1: Install TouchDesigner

1. Download it from <https://derivative.ca/download>, install it, and create the free Non-Commercial key when it asks.
2. Open it. You see a network of connected boxes. Each box is an **operator**.
3. Learn these controls:

| Action | Control |
|---|---|
| Add an operator | `Tab` |
| Move around / zoom | Drag the background / mouse wheel |
| Go into a component / go back out | `I` / `U` |
| Show or hide parameters | `P` |

The colours are operator families: **TOP** (purple) is images, **CHOP** (green) is numbers and motion, **SOP** (blue) is shapes, **DAT** (pink) is text and code, **MAT** (yellow) is materials, **COMP** (grey) is containers and 3D objects.

**Graphics card:** the official requirement is an AMD Radeon 5000 series or better with 4 GB of graphics memory. It doesn't say whether integrated AMD graphics are supported, so test early if your PC has them.

## Step 2: Build the particles

1. Press `Tab`, choose **DAT**, then **Text**, and click to place it.
2. Open its editor, delete anything inside, and paste in all of `build_scene.py`.
3. Right-click the Text DAT and choose **Run Script**.
4. A component called `newyear` appears. Go inside and find `OUT` on the far right.
5. Move the mouse to gather snow. Hold the left button for a firework.

If nothing appears, open **Dialogs > Textport and DATs**. The script prints a list of problems there.

### What you are looking at

| Part | Operators | Job |
|---|---|---|
| Hand | `mouse` > `smooth` > `hand` | Gives x, y and fist (0 or 1) |
| Movement | `loop` > `sim` | Each pixel stores one particle's position and speed |
| Colour | `colour` | Snow, gold or firework colours |
| Drawing | `dots`, `cam`, `glowmat` > `draw` | Draws a dot for every particle |
| Light | `past` > `fade` > `trails` > `glow` > `OUT` | Trails and glow |

### Practice: change one thing at a time

Edit the numbers at the top of `sim_code`:

- `REACH` 0.50 to 0.80: the hand pulls from further away
- `SWIRL` 0.030 to 0.060: more spin
- `BURST` 1.30 to 2.00: bigger firework

Then select `fade` and change **Brightness 1** from 0.90 to 0.96 for longer trails.

**Too slow?** Set `PARTICLES = 64` at the top of `build_scene.py` and run it again. It makes a new copy and leaves the old one alone.

**Step 2 is done when** you can gather snow and set off a firework with the mouse.

## Next steps

3. **Camera:** install the free [MediaPipe plugin](https://github.com/torinmb/mediapipe-touchdesigner/releases) (get `release.zip`, not the source code) and feed its hand data into `hand` in place of the mouse.
4. **Tune** the fist detection and smoothing.
5. **New Year finale:** the particles form "2027".
6. **Polish**, and test it with 2-3 people.
7. **Record** the screen and your hand together, then publish.
