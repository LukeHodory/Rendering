from transform import Transform
import numpy as np


class OrthoCamera:
    def __init__(self, left, right, bottom, top, near, far):
        self.transform = Transform()
        self.left = left
        self.right = right
        self.bottom = bottom
        self.top = top
        self.near = near
        self.far = far

        self.ortho_transform = np.identity(4)
        self.ortho_transform[0, 0] = 2 / (self.right - self.left)
        self.ortho_transform[1, 1] = 2 / (self.far - self.near)
        self.ortho_transform[2, 2] = 2 / (self.top - self.bottom)

        self.ortho_transform[0, 3] = (- ((self.left + self.right) / (self.right - self.left)))
        self.ortho_transform[1, 3] = (- ((self.far + self.near) / (self.far - self.near)))
        self.ortho_transform[2, 3] = (- ((self.top + self.bottom) / (self.top - self.bottom)))

    def ratio(self):
        return abs((self.right - self.left) / (self.top - self.bottom))

    def project_point(self, p):
        # p is in world space -> transform to camera space
        p_camera = self.transform.apply_inverse_to_point(p)

        # p_camera to screen
        ortho_point = np.matmul(self.ortho_transform, np.append(p_camera, 1.0).transpose())

        return ortho_point[:3]

    def inverse_project_point(self, p):
        p_camera = np.matmul(np.linalg.inv(self.ortho_transform), np.append(p, 1.0).transpose())
        return self.transform.apply_to_point(p_camera[:3])


class PerspectiveCamera:
    def __init__(self, left, right, bottom, top, near, far):
        self.transform = Transform()
        self.left = left
        self.right = right
        self.bottom = bottom
        self.top = top
        self.near = near
        self.far = far

        self.ortho_transform = OrthoCamera(self.left, self.right, self.bottom, self.top, self.near, self.far)

        self.perspective_transform = np.identity(4)
        self.perspective_transform[0, 0] = self.near
        self.perspective_transform[1, 1] = self.near + self.far
        self.perspective_transform[2, 2] = self.near
        self.perspective_transform[1, 3] = -(self.near * self.far)
        self.perspective_transform[3, 1] = 1
        self.perspective_transform[3, 3] = 0

        self.perspective_inv = np.identity(4)
        self.perspective_inv[0, 0] = 1 / self.near
        self.perspective_inv[2, 2] = 1 / self.near
        self.perspective_inv[3, 3] = (self.near + self.far) / (self.near * self.far)
        self.perspective_inv[1, 3] = 1
        self.perspective_inv[3, 1] = 1 / (self.near * self.far)
        self.perspective_inv[3, 3] = 0

    def ratio(self):
        return abs((self.right - self.left) / (self.top - self.bottom))

    def project_point(self, p):
        p_camera = self.transform.apply_inverse_to_point(p)

        perspective_point = np.matmul(self.perspective_transform, np.append(p_camera, 1.0).transpose())
        corrected_point = perspective_point / (perspective_point[3])

        return np.matmul(self.ortho_transform.ortho_transform, corrected_point)[:3]

    def project_inverse_point(self, p):
        p1 = np.matmul(np.linalg.inv(self.ortho_transform.ortho_transform), np.append(p, 1.0).transpose())
        yc = (self.near * self.far) / (self.near + self.far - p1[1])
        p2 = p1 * yc
        final = np.matmul(np.linalg.inv(self.perspective_transform), p2.transpose())[:3]

        # y component of perspective inverse
        # Yc = (n * f) / (n + f - (O^-1 Ps)[1])

        return self.transform.apply_to_point(final[:3])

    @staticmethod
    def from_FOV(fov, near, far, ratio):
        left = np.tan(np.radians(fov) / 2) * abs(near)
        right = -left
        top = ratio * left
        bottom = -top

        return PerspectiveCamera(left, right, bottom, top, near, far)
