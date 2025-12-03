import cv2
import mediapipe as mp
import numpy as np
import time
import math

class HandTracker:
    def __init__(self,
                 mode=False,
                 maxHands=2,
                 detectionCon=0.6,
                 trackCon=0.6,
                 smooth_landmarks=True):
        
        self.mode = mode
        self.maxHands = maxHands
        self.detectionCon = detectionCon
        self.trackCon = trackCon

        self.smooth_landmarks = smooth_landmarks
        self.prev_landmarks = {0: None, 1: None}   # Store previous frames for smoothing
        self.alpha = 0.35   # smoothing factor (higher = more stable, lower = more raw)

        # Mediapipe Hands
        self.mpHands = mp.solutions.hands
        self.hands = self.mpHands.Hands(
            static_image_mode=self.mode,
            max_num_hands=self.maxHands,
            min_detection_confidence=self.detectionCon,
            min_tracking_confidence=self.trackCon,
            model_complexity=0  # MUCH faster + stable for real-time
        )

        self.mpDraw = mp.solutions.drawing_utils

    # ------------------------------------------
    # SMOOTH LANDMARKS (EMA Filter)
    # ------------------------------------------
    def smooth_points(self, current, prev):
        if prev is None:
            return current

        smoothed = []
        for (id1, x1, y1), (id2, x2, y2) in zip(current, prev):
            sx = int(self.alpha * x1 + (1 - self.alpha) * x2)
            sy = int(self.alpha * y1 + (1 - self.alpha) * y2)
            smoothed.append([id1, sx, sy])

        return smoothed

    # ------------------------------------------
    # PROCESS FRAME
    # ------------------------------------------
    def findHands(self, img, draw=True):
        imgRGB = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
        self.results = self.hands.process(imgRGB)

        if draw and self.results.multi_hand_landmarks:
            for handLms in self.results.multi_hand_landmarks:
                self.mpDraw.draw_landmarks(
                    img, handLms, self.mpHands.HAND_CONNECTIONS,
                    self.mpDraw.DrawingSpec(color=(0, 255, 255), thickness=2, circle_radius=2),
                    self.mpDraw.DrawingSpec(color=(255, 0, 255), thickness=3, circle_radius=3)
                )

        return img

    # ------------------------------------------
    # GET HAND LANDMARK POSITIONS
    # ------------------------------------------
    def findPosition(self, img, handNo=0, draw=True, return_label=True):

        lmList = []

        if not self.results.multi_hand_landmarks:
            return [], None

        if handNo >= len(self.results.multi_hand_landmarks):
            return [], None

        myHand = self.results.multi_hand_landmarks[handNo]

        # --------------------------------------
        # Get Left / Right Hand label
        # --------------------------------------
        label = "Unknown"
        if return_label and self.results.multi_handedness:
            handed = self.results.multi_handedness[handNo].classification[0].label
            # Use MediaPipe's label directly (it's already correct for mirrored camera)
            label = handed

        # --------------------------------------
        # Convert normalized coords → pixel coords
        # --------------------------------------
        h, w, c = img.shape
        for id, lm in enumerate(myHand.landmark):
            cx, cy = int(lm.x * w), int(lm.y * h)
            lmList.append([id, cx, cy])

        # --------------------------------------
        # Apply smoothing
        # --------------------------------------
        if self.smooth_landmarks:
            lmList = self.smooth_points(lmList, self.prev_landmarks.get(handNo))

        self.prev_landmarks[handNo] = lmList.copy()

        # --------------------------------------
        # Draw fingertip glow
        # --------------------------------------
        if draw:
            for tip_id in [4, 8, 12, 16, 20]:
                x, y = lmList[tip_id][1], lmList[tip_id][2]
                cv2.circle(img, (x, y), 7, (0, 255, 255), cv2.FILLED)
                cv2.circle(img, (x, y), 12, (0, 255, 255), 2)

        return lmList, label


# ----------------------------------------------------------
# Optional quick test
# ----------------------------------------------------------
if __name__ == "__main__":
    cap = cv2.VideoCapture(0)
    tracker = HandTracker()

    while True:
        success, img = cap.read()
        if not success:
            break

        img = tracker.findHands(img)
        lm, label = tracker.findPosition(img)

        if lm:
            print("Hand:", label, " Index Tip:", lm[8])

        cv2.imshow("Hand Tracker", img)
        if cv2.waitKey(1) & 0xFF == ord('q'):
            break
