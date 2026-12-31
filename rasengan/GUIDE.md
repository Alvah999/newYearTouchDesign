# Rasengan

A fan-made hand effect inspired by Naruto. Open your hand to form a spinning ball of energy in your palm. Make a fist to release it.

## In the browser

Online: <https://alvah999.github.io/newYearTouchDesign/rasengan/>. Or run it on your own computer:

1. In the main project folder, run `node serve.js`.
2. Open <http://localhost:8127/rasengan/> in Chrome or Edge.
3. Click **Turn on camera** and allow access.
4. Hold one open hand up, 50-100 cm away, until it says **Ready**.
5. Make a fist to release. Open your hand to form a new one.

A ninja headband appears on your forehead and follows your head. Use the **Headband** button to turn it on or off. If the picture is slow, turn it off. It tracks one face and one hand.

The ball grows as your hand gets closer. Without a camera, move the mouse, then click and hold to release.

The page needs internet to load the hand and face trackers. Your video is processed on your computer and is not uploaded.

## In TouchDesigner

1. Paste all of `build_scene.py` into a Text DAT.
2. Right-click the Text DAT and choose **Run Script**. This also turns on your webcam.
3. Go inside `rasengan` and look at `OUT`.
4. Move the mouse to move the ball. Hold the left button to release it.

Here the camera is only the background, and there is no headband. Hand control needs the MediaPipe plugin and comes later.

## Change the look

Edit these at the top of the shader (`ball_code` in TouchDesigner):

- `SPIN` 7.0: rotation speed
- `STRANDS` 9.0: higher gives finer lines
- `GLOW` 1.0: light around the ball
- `DEEP` and `CYAN`: the colours (red, green, blue)
