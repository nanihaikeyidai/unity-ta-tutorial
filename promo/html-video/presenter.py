"""Continuous image-space rig. All transforms use the clip clock in seconds."""
import math

import cv2
import numpy as np
from PIL import Image, ImageDraw


class Presenter:
    def __init__(self, path, mouth, pointer):
        source = Image.open(path).convert("RGBA")
        bounds = source.getchannel("A").getbbox()
        if not bounds:
            raise ValueError("Avatar is fully transparent")
        source = source.crop(bounds)
        scale = min(420 / source.height, 295 / source.width)
        w, h = round(source.width * scale), round(source.height * scale)
        self.art = source.resize((max(1, w), max(1, h)), Image.Resampling.LANCZOS)
        self.mouth = mouth
        self.pad = 24
        yy, xx = np.mgrid[-self.pad:h+self.pad, -self.pad:w+self.pad].astype("float32")
        x, y = xx / max(w, 1), yy / max(h, 1)
        # Feet stay planted. The shoulders lead the head through a smaller arc.
        self.xx, self.yy = xx, yy
        self.lean = np.clip(1-y, 0, 1)**1.5
        self.head = np.exp(-((y-mouth[1])/0.23)**4)
        # The supplied character holds the pointer on the viewer's left.
        # This broad, smooth field rotates the forearm and pointer together.
        arm = np.clip((0.38-x)/0.19, 0, 1)
        arm = arm*arm*(3-2*arm) * np.exp(-((y-0.31)/0.30)**4) * pointer
        self.arm_x = (yy-h*0.39)*arm
        self.arm_y = -(xx-w*0.30)*arm
        self.foot = h - yy
        self.size = (xx.shape[1], xx.shape[0])

    def frame(self, t, speech, emphasis):
        w, h = self.art.size
        x, y, width = self.mouth
        art = self.art.copy()
        opening = speech * (0.28 + 0.72 * math.sin(12*t + 0.6*math.sin(4*t))**2)
        if opening > 0.035:
            mx, my, mw = w*x, h*y, max(2, w*width)
            ImageDraw.Draw(art).ellipse((mx-mw/2, my-0.6, mx+mw/2, my+mw*0.65*opening),
                                        fill=(91, 43, 49, 255))
        breath = math.sin(2.1*t)
        lean = 3.6*math.sin(1.13*t) + 4.5*emphasis
        nod = emphasis*(1-math.cos(3.4*t))*1.9
        lift = 0.12*emphasis + 0.027*math.sin(1.42*t)
        map_x = self.xx - self.lean*lean + self.arm_x*lift
        map_y = self.yy - self.foot*0.0045*breath - self.head*nod + self.arm_y*lift
        # Premultiplication keeps the antialiased silhouette clean while warping.
        warped = cv2.remap(np.asarray(art.convert("RGBa")), map_x.astype(np.float32, copy=False), map_y.astype(np.float32, copy=False),
                           cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT)
        return Image.frombytes("RGBa", self.size, warped.tobytes()).convert("RGBA")

