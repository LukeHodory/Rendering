import numpy as np
import math
import time


def mag(x):
    return math.sqrt(sum(i ** 2 for i in x))


def barycentric_2d(v0, v1, v2, p, beta_denom, gamma_denom):
    if beta_denom == 0.0 or gamma_denom == 0.0: return -1, -1, -1

    beta_num = ((v0[2] - v2[2]) * p[0]) + ((v2[0] - v0[0]) * p[2]) + (v0[0] * v2[2]) - (v2[0] * v0[2])
    gamma_num = ((v0[2] - v1[2]) * p[0]) + ((v1[0] - v0[0]) * p[2]) + (v0[0] * v1[2]) - (v1[0] * v0[2])

    beta = beta_num * beta_denom
    gamma = gamma_num * gamma_denom
    alpha = 1 - beta - gamma

    return alpha, beta, gamma


def barycentric_denominators(v0, v1, v2):
    beta_denom = ((v0[2] - v2[2]) * v1[0]) + ((v2[0] - v0[0]) * v1[2]) + (v0[0] * v2[2]) - (v2[0] * v0[2])
    gamma_denom = ((v0[2] - v1[2]) * v2[0]) + ((v1[0] - v0[0]) * v2[2]) + (v0[0] * v1[2]) - (v1[0] * v0[2])
    if beta_denom != 0 and gamma_denom != 0:
        beta_denom = 1 / beta_denom
        gamma_denom = 1 / gamma_denom

    return beta_denom, gamma_denom


# TODO: specular component
def color(light_color, light_intensity, light_position, h, diffuse, ambient, s, ks, ke, position, normal):
    d = sum(math.pow(light_position[i] - position[i], 2) for i in range(0, 3))
    l = [light_position[i] - position[i] for i in range(0, 3)]
    cos_t = max(0.0, np.dot(normal, l) / (mag(l) * mag(normal)))

    e = light_color * light_intensity / d * cos_t
    specular = ks * pow(max(0, np.dot(normal, h)), ke) * s

    # lr = (kd * cd / pi + ks * cs * max(0, n dot h)^p) * e + ambient_light
    return (diffuse + specular) * e + ambient


class Renderer:
    def __init__(self, screen, camera, meshes, light):
        self.screen = screen
        self.camera = camera
        self.meshes = meshes
        self.light = light

    def render(self, shading, bg_color, ambient_light):
        time_start = time.time()
        image_buffer = np.full((self.screen.height, self.screen.width, 3), bg_color)
        z_buffer = np.full((self.screen.height, self.screen.width), np.inf)

        # light position
        lp = [self.light.transform.mat[i, 3] for i in range(0, 3)]
        # camera position
        cp = [self.camera.transform.mat[i, 3] for i in range(0, 3)]
        # camera normal
        cn = self.camera.transform.apply_to_normal([0, 1, 0])

        # half vector between light and camera normals
        h = np.array([lp[i] + cp[i] for i in range(0, 3)])
        h = h / mag(h)

        z_max, z_min = -np.inf, np.inf
        for mesh in self.meshes:
            for face in mesh.faces:
                vsc = [self.camera.project_point(mesh.transform.apply_to_point(mesh.verts[face[i]]))
                       for i in range(0, 3)]
                for vertex in vsc:
                    if float(vertex[1]) > z_max: z_max = vertex[1]
                    if float(vertex[1]) < z_min: z_min = vertex[1]

        for mesh in self.meshes:
            for normal_index, face in enumerate(mesh.faces):
                face_norm = mesh.transform.apply_to_normal(mesh.normals[normal_index])
                if np.dot(face_norm, cn) >= 0: continue

                # world space verts of face
                wv = [np.array(mesh.transform.apply_to_point(mesh.verts[i])) for i in face]
                # face position
                fp = wv[0] / 3.0 + wv[1] / 3.0 + wv[2] / 3.0
                # vertex screen coordinates
                vsc = [self.camera.project_point(mesh.transform.apply_to_point(mesh.verts[face[i]]))
                       for i in range(0, 3)]
                # vertex normals
                vn = [mesh.vertex_normals[i] for i in face]

                # bounding box for this face
                bottom, top, left, right = math.inf, 0, math.inf, 0
                pixel_coords = []
                for p in vsc:
                    x = int(self.screen.width * (p[0] + 1) / 2)
                    y = int(self.screen.height * (p[2] + 1) / 2)
                    pixel_coords.append([x, y])

                    if x < left: left = x
                    if x > right: right = x
                    if y < bottom: bottom = y
                    if y > top: top = y

                # light properties
                lc, li = self.light.color, self.light.intensity
                # diffuse component
                d = mesh.kd * mesh.diffuse_color / 3.14
                # ambient component
                a = mesh.ka * np.array(ambient_light)
                # specular color without full specular component
                s = mesh.specular_color

                # color of face for flat shading
                obj_color = color(lc, li, lp, h, d, a, s, mesh.ks, mesh.ke, fp, face_norm)
                # colors of vertices
                vc1, vc2, vc3 = [color(lc, li, lp, h, d, a, s, mesh.ks, mesh.ke, wv[i], vn[i]) for i in range(0, 3)]

                # this calculation doesn't have to be done for every pixel
                beta_denom, gamma_denom = barycentric_denominators(vsc[0], vsc[1], vsc[2])

                for x in range(left - 1, right + 1):
                    for y in range(bottom - 1, top + 1):
                        p = self.screen.pixel_to_screen(x, y)
                        alpha, beta, gamma = barycentric_2d(vsc[0], vsc[1], vsc[2], p, beta_denom, gamma_denom)
                        z = alpha * vsc[0][1] + beta * vsc[1][1] + gamma * vsc[2][1]

                        if 0.0 <= alpha <= 1.0 and 0.0 <= beta <= 1.0 and 0.0 <= gamma <= 1.0:
                            if z < z_buffer[x, y]:
                                if shading == "flat":
                                    image_buffer[x, y] = 255 * np.array(obj_color)
                                if shading == "barycentric":
                                    image_buffer[x, y] = 255 * np.array([alpha, beta, gamma])
                                if shading == "depth":
                                    image_buffer[x, y] = ((z - z_min) / (z_max - z_min)) * np.array([255, 255, 255])
                                if shading == "phong-blinn":
                                    
                                    pos = alpha * vsc[0] + beta * vsc[1] + gamma * vsc[2]
                                    norm = alpha * vn[0] + beta * vn[1] + gamma * vn[2]
                                    c = color(lc, li, lp, h, d, a, s, mesh.ks, mesh.ke, pos, norm)
                                    image_buffer[x, y] = 255 * np.array(c)

                                if shading == "gouraud":
                                    image_buffer[x, y] = 255 * np.array([alpha * vc1 + beta * vc2 + gamma * vc3])
                                z_buffer[x, y] = z

        self.screen.draw(image_buffer)
        print(time.time() - time_start)
        self.screen.show()
