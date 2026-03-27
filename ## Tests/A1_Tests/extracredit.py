from screen import Screen
import numpy as np


def in_triangle(currPoint, p1, p2):
    return (currPoint[0] - p1[0]) * (p2[1] - p1[1]) - (currPoint[1] - p1[1]) * (p2[0] - p1[0])
    # (x - x1)(y2 - y1) - (y - y1)(x2 - x1)


def draw_triangle(p, triangle_color, background_color):
    WIDTH = 500
    HEIGHT = 500

    DEFAULT_COLOR = (255, 0, 255)

    screen = Screen(WIDTH, HEIGHT)

    image_buffer = np.full((HEIGHT, WIDTH, 3), DEFAULT_COLOR)

    for row in range(HEIGHT):
        for col in range(WIDTH):
            color = background_color
            point = [int(row), int(col)]
            if (in_triangle(point, p[0], p[1]) >= 0
                    and in_triangle(point, p[1], p[2]) >= 0
                    and in_triangle(point, p[2], p[0]) >= 0):
                color = triangle_color
            # (x - x1)(y2 - y1) - (y - y1)(x2 - x1)

            image_buffer[col, row] = color

    screen.draw(image_buffer)
    screen.show()


if __name__ == '__main__':
    draw_triangle()
