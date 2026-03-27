import numpy as np
import math
import time

from PIL import Image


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


def persp_corr_barycentric_2d(v0, v1, v2, p, beta_denom, gamma_denom, vw):
    # Calculate the basic barycentric coordinates without perspective correction
    alpha, beta, gamma = barycentric_2d(v0, v1, v2, p, beta_denom, gamma_denom)

    if alpha >= 0 and beta >= 0 and gamma >= 0:
        Z1, Z2, Z3 = [1 / abs(vw[i][1]) for i in range(3)]  # Reciprocals of the vertex z-values
        persp_alpha = alpha * Z1
        persp_beta = beta * Z2
        persp_gamma = gamma * Z3
        # Normalize the perspective-corrected barycentric coordinates
        sum_persp = persp_alpha + persp_beta + persp_gamma
        persp_alpha /= sum_persp
        persp_beta /= sum_persp
        persp_gamma /= sum_persp
        return persp_alpha, persp_beta, persp_gamma
    else:
        return -1, -1, -1


class Renderer:
    def __init__(self, screen, camera, meshes, light):
        self.screen = screen
        self.camera = camera
        self.meshes = meshes
        self.light = light

        self.light_position = [self.light.transform.mat[i, 3] for i in range(3)]
        self.camera_position = [self.camera.transform.mat[i, 3] for i in range(3)]
        self.camera_normal = self.camera.transform.apply_to_normal([0, 1, 0])

        self.h = (np.array([self.light_position[i] + self.camera_position[i] for i in range(3)]) /
                  mag(np.array([self.light_position[i] + self.camera_position[i] for i in range(3)])))

    def color(self, diffuse, ambient, specular_color, ks, ke, position, normal):
        l = [self.light_position[i] - position[i] for i in range(3)]
        cos_theta = max(0.0, np.dot(normal, l) / (mag(l) * mag(normal)))
        d = sum(math.pow(self.light_position[i] - position[i], 2) for i in range(3))

        e = self.light.color * self.light.intensity * cos_theta / d
        specular = ks * pow(max(0, np.dot(normal, self.h)), ke) * specular_color

        # lr = (kd * cd / pi + ks * cs * max(0, n dot h)^p) * e + ambient_light
        return (diffuse + specular) * e + ambient

    def render(self, shading, bg_color, ambient_light):
        time_start = time.time()
        image_buffer = np.full((self.screen.height, self.screen.width, 3), bg_color)
        z_buffer = np.full((self.screen.height, self.screen.width), np.inf)

        z_max, z_min = -np.inf, np.inf
        for mesh in self.meshes:
            for face in mesh.faces:
                vs = [self.camera.project_point(mesh.transform.apply_to_point(mesh.verts[face[i]])) for i in range(3)]
                for vertex in vs:
                    if float(vertex[1]) > z_max: z_max = vertex[1]
                    if float(vertex[1]) < z_min: z_min = vertex[1]

        for mesh in self.meshes:

            # diffuse component
            d = mesh.kd * mesh.diffuse_color / 3.14
            # ambient component
            a = mesh.ka * np.array(ambient_light)
            # specular color without full specular component
            s = mesh.specular_color

            # image used for uv texturing
            texture = Image.open(mesh.texture, 'r')
            texture_data = np.asarray(texture)
            im_width, im_height = texture.size

            for normal_uv_index, face in enumerate(mesh.faces):
                # normal culling
                face_norm = mesh.transform.apply_to_normal(mesh.normals[normal_uv_index])
                if np.dot(face_norm, self.camera_normal) >= 0: continue

                # verts of face in world space
                vw = [np.array(mesh.transform.apply_to_point(mesh.verts[i])) for i in face]
                # face position
                fp = vw[0] / 3.0 + vw[1] / 3.0 + vw[2] / 3.0
                # verts of face in screen space
                vs = [self.camera.project_point(mesh.transform.apply_to_point(mesh.verts[face[i]])) for i in range(3)]
                # vertex normals
                vn = [mesh.vertex_normals[i] for i in face]

                # uv points of face
                uvp = np.array([mesh.uv_points[mesh.uv_faces[normal_uv_index][i]] for i in range(3)])

                # bounding box for this face
                bottom, top, left, right = math.inf, 0, math.inf, 0
                pixel_coords = []
                for p in vs:
                    x = int(self.screen.width * (p[0] + 1) / 2)
                    y = int(self.screen.height * (p[2] + 1) / 2)
                    pixel_coords.append([x, y])

                    if x < left: left = x
                    if x > right: right = x
                    if y < bottom: bottom = y
                    if y > top: top = y

                # color of face for flat shading
                face_color = self.color(d, a, s, mesh.ks, mesh.ke, fp, face_norm)
                # colors of vertices
                vc1, vc2, vc3 = [self.color(d, a, s, mesh.ks, mesh.ke, vw[i], vn[i]) for i in range(3)]
                # this calculation doesn't have to be done for every pixel
                beta_denom, gamma_denom = barycentric_denominators(vs[0], vs[1], vs[2])

                # fragment stage
                for x in range(max(0, left - 1), min(self.screen.width, right + 1)):
                    for y in range(max(0, bottom - 1), min(self.screen.height, top + 1)):
                        p = self.screen.pixel_to_screen(x, y)
                        alpha, beta, gamma = barycentric_2d(vs[0], vs[1], vs[2], p, beta_denom, gamma_denom)
                        z = alpha * vs[0][1] + beta * vs[1][1] + gamma * vs[2][1]

                        if 0.0 <= alpha <= 1.0 and 0.0 <= beta <= 1.0 and 0.0 <= gamma <= 1.0:
                            if z < z_buffer[x, y]:
                                # TODO
                                if shading == "uv-unshaded":
                                    p_alpha, p_beta, p_gamma = (
                                        persp_corr_barycentric_2d(vs[0], vs[1], vs[2], p, beta_denom, gamma_denom, vs))

                                    Z = [1 / vs[i][1] for i in range(3)]
                                    U = [uvp[i][0] * im_width / vs[i][1] for i in range(3)]
                                    V = [uvp[i][1] * im_height / vs[i][1] for i in range(3)]

                                    zi = p_alpha * Z[0] + p_beta * Z[1] + p_gamma * Z[2]
                                    ui = p_alpha * U[0] + p_beta * U[1] + p_gamma * U[2]
                                    vi = p_alpha * V[0] + p_beta * V[1] + p_gamma * V[2]

                                    zc = 1 / zi
                                    u = int(ui * zc)
                                    v = int(vi * zc)

                                    image_buffer[x, y] = texture_data[u][v][:3]
                                    # uv = alpha * uvp[0] + beta * uvp[1] + gamma * uvp[2]
                                    # uv = [int(uv[0] * im_width), int(uv[1] * im_height)]
                                    # image_buffer[x, y] = texture_data[uv[0]][uv[1]][:3]

                                if shading == "flat":
                                    image_buffer[x, y] = 255 * np.array(face_color)
                                if shading == "barycentric":
                                    image_buffer[x, y] = 255 * np.array([alpha, beta, gamma])
                                if shading == "depth":
                                    image_buffer[x, y] = ((z - z_min) / (z_max - z_min)) * np.array([255, 255, 255])
                                if shading == "gouraud":
                                    image_buffer[x, y] = 255 * np.array([alpha * vc1 + beta * vc2 + gamma * vc3])
                                if shading == "phong-blinn":
                                    pos = alpha * vs[0] + beta * vs[1] + gamma * vs[2]
                                    norm = alpha * vn[0] + beta * vn[1] + gamma * vn[2]
                                    c = self.color(d, a, s, mesh.ks, mesh.ke, pos, norm)
                                    image_buffer[x, y] = 255 * np.array(c)
                                z_buffer[x, y] = z

        self.screen.draw(image_buffer)
        print(time.time() - time_start)
        self.screen.show()
