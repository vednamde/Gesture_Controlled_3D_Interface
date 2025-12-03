import math
import numpy as np

class GestureEngine:
    def __init__(self):
        # smoothing memory
        self.prev_scale = None
        self.prev_rotation = None

        # swipe detection memory
        self.track_history = []
        self.history_size = 7
        self.swipe_cooldown = 0
        self.SWIPE_VELOCITY_THRESHOLD = 8   # px/frame in X direction

        # pinch normalization
        self.PINCH_MIN = 18
        self.PINCH_MAX = 160

        # smoothing factor
        self.ALPHA = 0.25

    # ---------------------------
    # Utility helpers
    # ---------------------------
    def dist(self, p1, p2):
        x1, y1 = p1[1], p1[2]
        x2, y2 = p2[1], p2[2]
        return math.hypot(x2 - x1, y2 - y1)

    def ema(self, prev, curr):
        if prev is None:
            return curr
        return self.ALPHA * curr + (1 - self.ALPHA) * prev

    # ---------------------------
    # 1. Accurate Pinch (Scale)
    # ---------------------------
    def get_scale(self, lm):
        if len(lm) < 9:
            return 1.0

        thumb = lm[4]
        index = lm[8]

        pinch = self.dist(thumb, index)

        # Normalize pinch → scale
        scale = np.interp(pinch, 
                          [self.PINCH_MIN, self.PINCH_MAX],
                          [0.5, 3.0])

        # Smooth scale
        scale = self.ema(self.prev_scale, scale)
        self.prev_scale = scale
        return float(scale)

    # ---------------------------
    # 2. Improved Rotation (Wrist-to-Index Angle)
    # ---------------------------
    def get_rotation(self, lm):
        if len(lm) < 9:
            return 0
        
        wrist = lm[0]
        index_tip = lm[8]  # Use index finger tip for more intuitive control

        # Calculate angle from wrist to index finger
        dx = index_tip[1] - wrist[1]
        dy = index_tip[2] - wrist[2]
        
        # Convert to degrees (0-360)
        ang = math.degrees(math.atan2(dy, dx))
        
        # Normalize to -180 to 180 range
        ang = (ang + 180) % 360 - 180

        # Less aggressive smoothing for more responsive rotation
        if self.prev_rotation is not None:
            # Only smooth if change is small (reduce lag)
            diff = abs(ang - self.prev_rotation)
            if diff < 30:  # Small movements get smoothed
                ang = 0.6 * ang + 0.4 * self.prev_rotation
        
        self.prev_rotation = ang

        return float(ang)

    # ---------------------------
    # 3. Accurate Grab Detection using Curl
    # ---------------------------
    def finger_curl(self, tip, pip, wrist):
        """ >0.5 = curled, <0.5 = extended """
        tip_dist = self.dist(wrist, tip)
        pip_dist = self.dist(wrist, pip)
        return 1 if tip_dist < pip_dist else 0

    def is_grab(self, lm):
        if len(lm) < 21:
            return False

        wrist = lm[0]

        curls = [
            self.finger_curl(lm[8], lm[6], wrist),   # index
            self.finger_curl(lm[12], lm[10], wrist), # middle
            self.finger_curl(lm[16], lm[14], wrist), # ring
            self.finger_curl(lm[20], lm[18], wrist)  # pinky
        ]

        return sum(curls) >= 3  # at least 3 curled = grab

    # ---------------------------
    # 4. Very Accurate Pointing Detection
    # ---------------------------
    def is_pointing(self, lm):
        if len(lm) < 21:
            return False
        
        wrist = lm[0]

        index_extended = self.dist(wrist, lm[8]) > self.dist(wrist, lm[6])
        middle_folded = self.dist(wrist, lm[12]) < self.dist(wrist, lm[10])
        ring_folded = self.dist(wrist, lm[16]) < self.dist(wrist, lm[14])
        pinky_folded = self.dist(wrist, lm[20]) < self.dist(wrist, lm[18])

        return index_extended and (middle_folded and ring_folded and pinky_folded)

    # ---------------------------
    # 5. Swipe Detection (Velocity-based + Cooldown)
    # ---------------------------
    def detect_swipe(self, lm):
        if len(lm) < 9:
            return None

        x = lm[8][1]  # index fingertip X

        self.track_history.append(x)
        if len(self.track_history) > self.history_size:
            self.track_history.pop(0)

        if self.swipe_cooldown > 0:
            self.swipe_cooldown -= 1
            return None

        if len(self.track_history) < 3:
            return None

        # velocity = change over time
        velocity = self.track_history[-1] - self.track_history[0]

        if velocity > self.SWIPE_VELOCITY_THRESHOLD * 2:
            self.swipe_cooldown = 10
            return "RIGHT"

        if velocity < -self.SWIPE_VELOCITY_THRESHOLD * 2:
            self.swipe_cooldown = 10
            return "LEFT"

        return None

    # ---------------------------
    # 6. Movement Vector
    # ---------------------------
    def get_position(self, lm):
        if len(lm) < 1:
            return (0, 0)
        return (lm[0][1], lm[0][2])

    # ---------------------------
    # MAIN OUTPUT (Final API)
    # ---------------------------
    def process_gestures(self, lm):
        if not lm:
            return {}

        return {
            "scale": self.get_scale(lm),
            "rotation": self.get_rotation(lm),
            "position": self.get_position(lm),
            "grab": self.is_grab(lm),
            "pointing": self.is_pointing(lm),
            "swipe": self.detect_swipe(lm)
        }
