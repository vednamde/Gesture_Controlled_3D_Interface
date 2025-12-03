class Controller:
    def __init__(self):
        self.scale = 1.0
        self.rotation_y = 0.0
        self.pos_x = 0.0
        self.pos_y = 0.0

        # Modes
        self.draw_points = []

        # Replay / Recording
        self.recording = False
        self.recorded_gestures = []
        self.playing = False
        self.play_index = 0

        # UI message
        self.ui_message = ""

        # Smoothing factors
        self.scale_alpha = 0.18      # scale smoothing
        self.rotate_alpha = 0.17     # rotation smoothing
        self.position_alpha = 0.20   # position smoothing

    # -------------------------------------------------
    # MAIN UPDATE FUNCTION
    # -------------------------------------------------
    def update(self, g_right, g_left=None, sound_manager=None):

        # --- PLAYBACK MODE --------------------------------
        if self.playing:
            if self.play_index < len(self.recorded_gestures):
                g_right = self.recorded_gestures[self.play_index]
                self.play_index += 1
            else:
                self.playing = False
                self.ui_message = "Replay Finished"
                return

        # --- RECORDING MODE -------------------------------
        if self.recording and g_right:
            self.recorded_gestures.append(g_right)

        # If no right-hand data → skip
        if not g_right:
            return

        # =================================================
        # LEFT HAND CONTROLS (MODE & UI)
        # =================================================
        if g_left:
            # Left hand grab to clear any accidental points
            if g_left.get("grab"):
                if self.draw_points:
                    self.draw_points = []
                    self.ui_message = "Canvas Cleared"
                    if sound_manager: sound_manager.play("select")

        # =================================================
        # RIGHT HAND CONTROLS (Main Interactions)
        # =================================================

        # ----------------------------------------------
        # 1. SCALE — Use accurate scale from gesture engine
        # ----------------------------------------------
        if "scale" in g_right:
            tgt = g_right["scale"]
            # smooth
            self.scale += (tgt - self.scale) * self.scale_alpha
            self.scale = max(0.2, min(self.scale, 3.0))

        # ----------------------------------------------
        # 2. ROTATION — more responsive
        # ----------------------------------------------
        if "rotation" in g_right:
            tgt = g_right["rotation"]
            # Faster response with less smoothing
            self.rotation_y += (tgt - self.rotation_y) * 0.35

        # ----------------------------------------------
        # 3. POSITION — wrist controls object center
        # ----------------------------------------------
        if "position" in g_right:
            raw_x, raw_y = g_right["position"]
            # normalize to -1 .. +1 range
            tx = (raw_x / 640.0) * 2 - 1
            ty = -((raw_y / 480.0) * 2 - 1)
            self.pos_x += (tx - self.pos_x) * self.position_alpha
            self.pos_y += (ty - self.pos_y) * self.position_alpha

        # ----------------------------------------------
        # 4. GRAB
        # ----------------------------------------------
        if g_right.get("grab"):
            self.ui_message = "OBJECT GRABBED"

        # Update UI for special modes
        if self.recording:
            self.ui_message = "RECORDING..."
        if self.playing:
            self.ui_message = "REPLAYING..."

    # -------------------------------------------------
    # RECORDING
    # -------------------------------------------------
    def toggle_recording(self):
        self.recording = not self.recording
        if self.recording:
            self.recorded_gestures = []
            self.ui_message = "Recording Started"
        else:
            self.ui_message = "Recording Saved"

    def start_replay(self):
        if self.recorded_gestures:
            self.playing = True
            self.play_index = 0
            self.ui_message = "Replay Started"

    # -------------------------------------------------
    # RETURN STATE TO RENDERER
    # -------------------------------------------------
    def get_state(self):
        return {
            "scale": self.scale,
            "rotation": self.rotation_y,
            "pos_x": self.pos_x,
            "pos_y": self.pos_y,
            "ui_message": self.ui_message,
            "draw_points": self.draw_points
        }
