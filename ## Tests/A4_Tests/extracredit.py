from screen import Screen
from mesh import Mesh
# from transform import Transform
from camera import OrthoCamera

import numpy as np


def render_triangle():
    width = 500
    height = 500

    # define 3D triangle in world space
    triangle = Mesh()
    triangle.verts = [np.array([-0.5, -0.5, 0.25]), np.array([-1.0, -0.65, 0.5]), np.array([-0.75, -0.85, 0.65])]
    triangle.faces = [[2, 1, 0]]
    triangle.normals = [np.array([0, 1, 0])]

    # define an ortho camera
    camera = OrthoCamera(01.5, -1.5, -1.5, 1.5, -1, -50)
    camera.transform.set_position(-.5, 0, 0)

    # define a screen and background/foreground colors for silhouette
    bg_color = (255, 255, 255)
    obj_color = (0, 0, 0)

    screen = Screen(width, height)
    image_buffer = np.full((height, width, 3), bg_color)

    verts_screen_coords = [camera.project_point(triangle.transform.apply_to_point(p)) for p in triangle.verts]
    
    # DONE: transform verts_screen_coords from screen (canonical view volume) to pixel coordinates
    # finds coords by scaling points up so the view volume begins at 0 and then multiplying by width and height
    pixel_coords = []
    for p in verts_screen_coords:
        x = int(width * (p[0] + camera.right) / (camera.right - camera.left))
        y = int(height * (p[2] + camera.top) / (camera.top - camera.bottom))
        pixel_coords.append([x, y])

    # x = width * (Px + camera.right) / (camera.right - camera.left)
    # y = height * (Pz + camera.top) / (camera.top - camera.bottom)

    # DONE: determine which pixels to check for rendering triangle (bounding box in pixel coordinates)
    # just checks if pixels are inside view volume
    for p in pixel_coords:
        if p[0] < 0 or p[0] > width or p[1] < 0 or p[1] > height:
            pixel_coords.remove(p)

    # DONE: loop over pixels, check which are inside the triangle and set image_buffer at that pixel = obj_color.

    def in_triangle(currPoint, p1, p2):
        return (currPoint[0] - p1[0]) * (p2[1] - p1[1]) - (currPoint[1] - p1[1]) * (p2[0] - p1[0])

    for row in range(height):
        for col in range(width):
            point = [int(row), int(col)]

            if (in_triangle(point, pixel_coords[0], pixel_coords[1]) >= 0
                    and in_triangle(point, pixel_coords[1], pixel_coords[2]) >= 0
                    and in_triangle(point, pixel_coords[2], pixel_coords[0]) >= 0):

                image_buffer[col, row] = obj_color

    # rotates buffer 270 degrees
    # very silly solution to orientation problem
    image_buffer = np.rot90(image_buffer, 3)

    screen.draw(image_buffer)

    screen.show()


if __name__ == '__main__':
    render_triangle()
