import numpy as np

import camera
import light
import mesh
import renderer
import screen

# from screen import Screen
# from mesh import Mesh
# from renderer import Renderer
# from light import PointLight


if __name__ == '__main__':
    screen = screen.Screen(500, 500)

    camera = camera.PerspectiveCamera(-1.0, 1.0, -1.0, 1.0, 1.0, 20)
    camera.transform.set_position(0, -4, 0)
    
    cube = mesh.Mesh.from_stl(
        "unit_cube.stl", "../images/cat.jpg", np.array([0.6, 0.0, 1.0]),
        np.array([1.0, 1.0, 1.0]), 0.05, 1.0, 0.2, 100)
    cube.transform.set_position(0, -5, 0)
    cube.transform.set_rotation(45, 180, -45)

    light = light.PointLight(50.0, np.array([1, 1, 1]))
    light.transform.set_position(4, -4, -3)

    renderer = renderer.Renderer(screen, camera, [cube], light)
    renderer.render("flat", [80, 80, 80], [0.2, 0.2, 0.2])

    screen.show()
