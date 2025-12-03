import pygame
from pygame.locals import *
from OpenGL.GL import *
from OpenGL.GLU import *
import math
import time
import cv2

class Renderer:
    def __init__(self, width=800, height=600):
        self.width = width
        self.height = height

        self.init_window()

        # Predefine line smoothing
        glEnable(GL_BLEND)
        glEnable(GL_LINE_SMOOTH)
        glHint(GL_LINE_SMOOTH_HINT, GL_NICEST)
        glBlendFunc(GL_SRC_ALPHA, GL_ONE_MINUS_SRC_ALPHA)

        # Cube vertices
        self.vertices = (
            (1, -1, -1), (1, 1, -1), (-1, 1, -1), (-1, -1, -1),
            (1, -1, 1),  (1, 1, 1),  (-1, -1, 1),  (-1, 1, 1)
        )

        self.edges = (
            (0,1),(0,3),(0,4),(2,1),(2,3),
            (2,7),(6,3),(6,4),(6,7),(5,1),
            (5,4),(5,7)
        )

        self.font = pygame.font.SysFont("Arial", 32)
        self.small_font = pygame.font.SysFont("Arial", 16)

        self.startup_anim = 0
        self.show_help = False

    # ------------------------------------------------------
    # WINDOW + PROJECTION INITIALIZATION
    # ------------------------------------------------------
    def init_window(self):
        pygame.init()
        pygame.display.set_mode((self.width, self.height), DOUBLEBUF | OPENGL)
        pygame.display.set_caption("Tony Stark UI - Renderer")

        glEnable(GL_DEPTH_TEST)
        glDepthFunc(GL_LEQUAL)
        
        # Initialize Texture
        self.camera_texture = glGenTextures(1)

        self.apply_perspective()

    def apply_perspective(self):
        glMatrixMode(GL_PROJECTION)
        glLoadIdentity()
        gluPerspective(45, self.width / self.height, 0.1, 50)
        glMatrixMode(GL_MODELVIEW)
        glLoadIdentity()
        glTranslatef(0, 0, -5)

    # ------------------------------------------------------
    # BASIC DRAWING FUNCTIONS
    # ------------------------------------------------------
    def draw_circle(self, radius, segments=40):
        glBegin(GL_LINE_LOOP)
        for i in range(segments):
            a = i * (2 * math.pi / segments)
            glVertex3f(math.cos(a) * radius, math.sin(a) * radius, 0)
        glEnd()

    def draw_arc(self, radius, a1, a2, segments=40):
        glBegin(GL_LINE_STRIP)
        a1 = math.radians(a1)
        a2 = math.radians(a2)
        step = (a2 - a1) / segments
        for i in range(segments + 1):
            a = a1 + i * step
            glVertex3f(math.cos(a) * radius, math.sin(a) * radius, 0)
        glEnd()

    def draw_text(self, text, x, y, small=False):
        font = self.small_font if small else self.font
        surf = font.render(text, True, (255, 255, 255))
        data = pygame.image.tostring(surf, "RGBA", True)
        glWindowPos2f(x, y)
        glDrawPixels(surf.get_width(), surf.get_height(), GL_RGBA, GL_UNSIGNED_BYTE, data)

    # ------------------------------------------------------
    # 3D OBJECT
    # ------------------------------------------------------
    def draw_cube(self):
        glColor3f(0, 1, 1) # Cyan

        glBegin(GL_LINES)
        for e in self.edges:
            for v in e:
                glVertex3fv(self.vertices[v])
        glEnd()

    # ------------------------------------------------------
    # APPLY TRANSFORMS FOR OBJECT
    # ------------------------------------------------------
    def apply_transforms(self, state):
        glLoadIdentity()
        # gluPerspective should ONLY be in Projection matrix (handled in init/resize)
        # We just need to move the object into the view volume
        glTranslatef(0, 0, -5)

        # Startup animation
        if self.startup_anim < 60:
            s = self.startup_anim / 60
            glScalef(s, s, s)
            self.startup_anim += 1

        # Apply user transforms
        glTranslatef(state["pos_x"] * 2.5, state["pos_y"] * 2.0, 0)
        glScalef(state["scale"], state["scale"], state["scale"])

        glRotatef(state["rotation"], 0, 0, 1)
        glRotatef(25, 1, 0, 0)

    # ------------------------------------------------------
    # 3D DRAWING (AIR DRAW POINTS)
    # ------------------------------------------------------
    def draw_air_lines(self, pts):
        if len(pts) < 2:
            return
        glLineWidth(2)
        glColor3f(1, 0.5, 0)
        glBegin(GL_LINE_STRIP)
        for p in pts:
            glVertex3f(p[0], p[1], p[2])
        glEnd()

    def draw_camera_feed(self, frame):
        if frame is None:
            return

        # Flip BOTH horizontally + vertically to match MediaPipe input
        frame = cv2.flip(frame, -1)

        # Convert BGR → RGB
        frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)

        h, w, c = frame.shape

        # Upload texture
        glBindTexture(GL_TEXTURE_2D, self.camera_texture)
        glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MIN_FILTER, GL_LINEAR)
        glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MAG_FILTER, GL_LINEAR)
        glTexImage2D(GL_TEXTURE_2D, 0, GL_RGB, w, h, 0,
                     GL_RGB, GL_UNSIGNED_BYTE, frame)

        # Draw quad in bottom-right
        glEnable(GL_TEXTURE_2D)
        glColor3f(1, 1, 1)

        glBegin(GL_QUADS)

        # Scale camera feed with window size
        cam_w = self.width // 4
        cam_h = int(cam_w * 0.75)
        
        x1, y1 = self.width - cam_w - 20, 20
        x2, y2 = self.width - 20, 20 + cam_h

        glTexCoord2f(0, 0); glVertex2f(x1, y1)
        glTexCoord2f(1, 0); glVertex2f(x2, y1)
        glTexCoord2f(1, 1); glVertex2f(x2, y2)
        glTexCoord2f(0, 1); glVertex2f(x1, y2)

        glEnd()

        glDisable(GL_TEXTURE_2D)

    # ------------------------------------------------------
    # 2D HOLOGRAM UI OVERLAY
    # ------------------------------------------------------
    def draw_ui(self, state):
        glMatrixMode(GL_PROJECTION)
        glPushMatrix()
        glLoadIdentity()
        gluOrtho2D(0, self.width, 0, self.height)

        glMatrixMode(GL_MODELVIEW)
        glPushMatrix()
        glLoadIdentity()

        # Animation time
        t = pygame.time.get_ticks() / 1000.0
        pulse = (math.sin(t * 2) + 1) / 2  # 0-1 pulse

        # ===== STATUS BAR (TOP) =====
        glColor4f(0, 0.8, 1, 0.3)
        glBegin(GL_QUADS)
        glVertex2f(0, self.height - 50)
        glVertex2f(self.width, self.height - 50)
        glVertex2f(self.width, self.height)
        glVertex2f(0, self.height)
        glEnd()
        
        # Status bar border
        glColor3f(0, 1, 1)
        glLineWidth(2)
        glBegin(GL_LINE_LOOP)
        glVertex2f(0, self.height - 50)
        glVertex2f(self.width, self.height - 50)
        glVertex2f(self.width, self.height)
        glVertex2f(0, self.height)
        glEnd()

        # ===== ENHANCED RADIAL GRAPHS =====
        scale = state.get("scale", 1.0)
        rot = state.get("rotation", 0) % 360
        
        # LEFT: Scale Meter with Glow
        glPushMatrix()
        glTranslatef(120, 110, 0)
        
        # Background arc
        glColor4f(0, 0.3, 0.5, 0.5)
        glLineWidth(3)
        self.draw_arc(50, 0, 180)
        
        # Active arc with gradient effect
        scale_angle = (scale / 3.0) * 180
        glColor3f(0, 1, 1)
        glLineWidth(4)
        self.draw_arc(52, 0, scale_angle)
        
        # Glow effect
        glColor4f(0, 1, 1, 0.3 * pulse)
        glLineWidth(8)
        self.draw_arc(52, 0, scale_angle)
        
        # Center dot
        glPointSize(8)
        glBegin(GL_POINTS)
        glColor3f(0, 1, 1)
        glVertex2f(0, 0)
        glEnd()
        
        glPopMatrix()

        # RIGHT: Rotation Meter with Glow
        glPushMatrix()
        glTranslatef(self.width - 200, 110, 0)
        
        # Background circle
        glColor4f(0.5, 0, 0.5, 0.5)
        glLineWidth(3)
        self.draw_circle(50)
        
        # Active arc
        glColor3f(1, 0, 1)
        glLineWidth(4)
        self.draw_arc(52, 0, rot)
        
        # Glow
        glColor4f(1, 0, 1, 0.3 * pulse)
        glLineWidth(8)
        self.draw_arc(52, 0, rot)
        
        # Center dot
        glPointSize(8)
        glBegin(GL_POINTS)
        glColor3f(1, 0, 1)
        glVertex2f(0, 0)
        glEnd()
        
        glPopMatrix()

        # ===== CORNER BRACKETS (Camera Frame) =====
        cam_w = self.width // 4
        cam_h = int(cam_w * 0.75)
        x1, y1 = self.width - cam_w - 20, 20
        x2, y2 = self.width - 20, 20 + cam_h
        
        bracket_size = 20
        glColor4f(0, 1, 1, 0.8 + 0.2 * pulse)
        glLineWidth(3)
        
        # Top-left bracket
        glBegin(GL_LINES)
        glVertex2f(x1, y2)
        glVertex2f(x1 + bracket_size, y2)
        glVertex2f(x1, y2)
        glVertex2f(x1, y2 - bracket_size)
        glEnd()
        
        # Top-right bracket
        glBegin(GL_LINES)
        glVertex2f(x2, y2)
        glVertex2f(x2 - bracket_size, y2)
        glVertex2f(x2, y2)
        glVertex2f(x2, y2 - bracket_size)
        glEnd()
        
        # Bottom-left bracket
        glBegin(GL_LINES)
        glVertex2f(x1, y1)
        glVertex2f(x1 + bracket_size, y1)
        glVertex2f(x1, y1)
        glVertex2f(x1, y1 + bracket_size)
        glEnd()
        
        # Bottom-right bracket
        glBegin(GL_LINES)
        glVertex2f(x2, y1)
        glVertex2f(x2 - bracket_size, y1)
        glVertex2f(x2, y1)
        glVertex2f(x2, y1 + bracket_size)
        glEnd()

        # ===== GESTURE STRENGTH BARS =====
        bar_x = 50
        bar_y = self.height - 150
        bar_w = 200
        bar_h = 15
        
        # Scale bar
        self.draw_text("SCALE", bar_x, bar_y + 60, small=True)
        glColor4f(0, 0.5, 1, 0.3)
        glBegin(GL_QUADS)
        glVertex2f(bar_x, bar_y + 40)
        glVertex2f(bar_x + bar_w, bar_y + 40)
        glVertex2f(bar_x + bar_w, bar_y + 40 + bar_h)
        glVertex2f(bar_x, bar_y + 40 + bar_h)
        glEnd()
        
        fill_w = (scale / 3.0) * bar_w
        glColor3f(0, 1, 1)
        glBegin(GL_QUADS)
        glVertex2f(bar_x, bar_y + 40)
        glVertex2f(bar_x + fill_w, bar_y + 40)
        glVertex2f(bar_x + fill_w, bar_y + 40 + bar_h)
        glVertex2f(bar_x, bar_y + 40 + bar_h)
        glEnd()

        # ===== SCANLINE EFFECT =====
        scan_y = (t * 100) % self.height
        glColor4f(0, 1, 1, 0.1)
        glLineWidth(1)
        glBegin(GL_LINES)
        glVertex2f(0, scan_y)
        glVertex2f(self.width, scan_y)
        glEnd()

        # ===== TEXT OVERLAYS =====
        # Status bar text
        self.draw_text("GESTURE CONTROL SYSTEM", self.width // 2 - 200, self.height - 35)
        self.draw_text(f"FPS: {int(pygame.time.Clock().get_fps())}", self.width - 150, self.height - 35, small=True)
        
        # Metrics
        self.draw_text(f"Scale: {scale:.2f}", 50, 30, small=True)
        self.draw_text(f"Rotation: {int(rot)}°", 50, 10, small=True)

        # Message with fade effect
        msg = state.get("ui_message", "")
        if msg:
            msg_alpha = min(1.0, pulse + 0.5)
            glColor4f(1, 1, 0, msg_alpha)
            self.draw_text(msg, self.width // 2 - 150, self.height // 2)

        # Help overlay
        if self.show_help:
            y = self.height - 200
            glColor4f(0, 0, 0, 0.8)
            glBegin(GL_QUADS)
            glVertex2f(30, y - 120)
            glVertex2f(500, y - 120)
            glVertex2f(500, y + 20)
            glVertex2f(30, y + 20)
            glEnd()
            
            glColor3f(0, 1, 1)
            self.draw_text("CONTROLS:", 40, y); y -= 25
            self.draw_text("Right Hand: Move, Rotate, Pinch (Scale)", 40, y, True); y -= 20
            self.draw_text("Left Grab: Clear Canvas", 40, y, True); y -= 20
            self.draw_text("Keys: 'r' Record | 'p' Replay | 'h' Help | 'q' Quit", 40, y, True)
        else:
            glColor4f(0, 1, 1, 0.5 + 0.3 * pulse)
            self.draw_text("Press 'h' for Help", 50, self.height - 70, True)

        glMatrixMode(GL_PROJECTION)
        glPopMatrix()
        glMatrixMode(GL_MODELVIEW)
        glPopMatrix()

    # ------------------------------------------------------
    # MAIN RENDER LOOP
    # ------------------------------------------------------
    def render(self, state, camera_frame):

        # Handle events
        actions = []
        for e in pygame.event.get():
            if e.type == pygame.QUIT:
                return None
            if e.type == pygame.KEYDOWN:
                if e.key == pygame.K_h:
                    self.show_help = not self.show_help
                elif e.key == pygame.K_q:
                    return None
                elif e.key == pygame.K_r:
                    actions.append('record')
                elif e.key == pygame.K_p:
                    actions.append('replay')

        # ------------------------------------------------
        # STEP 1: CLEAR
        # ------------------------------------------------
        glClear(GL_COLOR_BUFFER_BIT | GL_DEPTH_BUFFER_BIT)

        # ------------------------------------------------
        # STEP 2: 3D MODE (Perspective) → Draw Object
        # ------------------------------------------------
        glMatrixMode(GL_PROJECTION)
        glLoadIdentity()
        gluPerspective(45, self.width / self.height, 0.1, 50)
        glMatrixMode(GL_MODELVIEW)
        glLoadIdentity()
        glTranslatef(0, 0, -5)

        # Draw cube
        glPushMatrix()
        self.apply_transforms(state)
        self.draw_cube()
        glPopMatrix()

        # Draw 3D hologram rings
        glPushMatrix()
        self.apply_transforms(state)
        glColor3f(0.2, 0.2, 1)
        glRotatef((pygame.time.get_ticks() * 0.05) % 360, 0, 1, 0)
        self.draw_circle(1.7)
        glRotatef(90, 1, 0, 0)
        self.draw_circle(1.7)
        glPopMatrix()
        
        # Air Drawing
        glPushMatrix()
        glTranslatef(0, 0, -5)
        self.draw_air_lines(state.get("draw_points", []))
        glPopMatrix()

        # ------------------------------------------------
        # STEP 3: SWITCH TO 2D (Ortho)
        # ------------------------------------------------
        glMatrixMode(GL_PROJECTION)
        glPushMatrix()
        glLoadIdentity()
        gluOrtho2D(0, self.width, 0, self.height)

        glMatrixMode(GL_MODELVIEW)
        glPushMatrix()
        glLoadIdentity()

        # ------------------------------------------------
        # STEP 4: Draw Camera Feed OVERLAY
        # ------------------------------------------------
        self.draw_camera_feed(camera_frame)

        # ------------------------------------------------
        # STEP 5: Draw UI Overlay
        # ------------------------------------------------
        self.draw_ui(state)

        # ------------------------------------------------
        # STEP 6: Restore Projection
        # ------------------------------------------------
        glMatrixMode(GL_PROJECTION)
        glPopMatrix()
        glMatrixMode(GL_MODELVIEW)
        glPopMatrix()

        # ------------------------------------------------
        # FINAL: Swap buffers
        # ------------------------------------------------
        pygame.display.flip()
        return actions
