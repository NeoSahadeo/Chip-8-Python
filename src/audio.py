import pygame
import numpy as np


class Sound:
    def __init__(self):
        pygame.mixer.init(channels=1, buffer=2000)
        t = np.linspace(0, 1, 44100, endpoint=False)
        wave = (0.2 * 32767 * np.sin(2 * np.pi * 420 * t)).astype(np.int16)

        self.sound = pygame.sndarray.make_sound(wave)

    def play(self):
        self.sound.stop()
        self.sound.play(loops=-1)

    def stop(self):
        self.sound.stop()
