import pygame
import numpy as np
pygame.init()


class Screen:
    def __init__(self, width, height):
        self.width = width
        self.height = height

        self.screen = None
        self.newBuffer = None

    def ratio(self):
        return self.width / self.height

    def draw(self, buffer):
        self.newBuffer = buffer
        if buffer.shape[0] != self.width or buffer.shape[1] != self.height or buffer.shape[2] != 3:
            raise Exception("screen ratio does not match pixel ratio")

        self.screen = pygame.display.set_mode([buffer.shape[0], buffer.shape[1]])

    def show(self):
        self.newBuffer = np.fliplr(self.newBuffer)
        running = True
        while running:

            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    running = False

            pygame.pixelcopy.array_to_surface(self.screen, self.newBuffer)
            pygame.display.flip()

        pygame.quit()

    def screen_to_pixel(self, x, z):
        """Provides a pixel coordinate for the point with x, z coordinates in screen space"""
        return np.array([int((x + 1) * self.width / 2), int((z + 1) * self.height / 2)])

    def pixel_to_screen(self, x, y):
        """Provides a screen space coordinate for the pixel with x, y coordinates"""
        return np.array([(2 * (x + 0.5) / self.width) - 1.0, 0.0, (2 * (y + 0.5) / self.height) - 1.0])
