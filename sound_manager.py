import pygame
import numpy as np

class SoundManager:
    def __init__(self):
        pygame.mixer.init(frequency=44100, size=-16, channels=2, buffer=512)
        self.sounds = {}
        self.generate_sounds()

    def generate_sounds(self):
        # Generate synthesized sounds using numpy
        
        # 1. Startup (Rising Tone)
        duration = 1.0
        t = np.linspace(0, duration, int(44100 * duration), False)
        # Sweep from 200Hz to 800Hz
        freq = np.linspace(200, 800, len(t))
        wave = 0.5 * np.sin(2 * np.pi * freq * t) * np.exp(-3 * t) # Decay
        self.sounds['startup'] = self._make_sound(wave)

        # 2. Swipe (Whoosh - Filtered Noise)
        duration = 0.3
        t = np.linspace(0, duration, int(44100 * duration), False)
        noise = np.random.uniform(-1, 1, len(t))
        envelope = np.exp(-10 * (t - 0.15)**2) # Gaussian envelope
        wave = 0.3 * noise * envelope
        self.sounds['swipe'] = self._make_sound(wave)

        # 3. Select / Grab (High Ping)
        duration = 0.2
        t = np.linspace(0, duration, int(44100 * duration), False)
        wave = 0.5 * np.sin(2 * np.pi * 1200 * t) * np.exp(-10 * t)
        self.sounds['select'] = self._make_sound(wave)
        
        # 4. Mode Switch (Tech Chirp)
        duration = 0.1
        t = np.linspace(0, duration, int(44100 * duration), False)
        wave = 0.5 * np.sin(2 * np.pi * 2000 * t) * np.exp(-20 * t)
        self.sounds['switch'] = self._make_sound(wave)

    def _make_sound(self, wave):
        # Convert float -1..1 to int16 -32768..32767
        audio = (wave * 32767).astype(np.int16)
        # Stereo
        stereo = np.column_stack((audio, audio))
        return pygame.sndarray.make_sound(stereo)

    def play(self, name):
        if name in self.sounds:
            self.sounds[name].play()
