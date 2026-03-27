import stl

from vector import Vector3
from transform import Transform
import numpy as np


class Mesh:
    def __init__(self, diffuse_color, specular_color, ka, kd, ks, ke):
        # Positions of vertex in local space (x, y, z)
        self.verts = []

        # List of 3 vertex indices that make face
        self.faces = []

        # Face normal, calculated using right-hand curl
        self.normals = []

        # Normals for vertexes of the mesh
        self.vertex_normals = []

        # Positions of points in unwrapped 2d mesh (u, v)
        self.uv_points = []

        # List of 3 UV point indices that make face
        self.uv_faces = []

        # Image used for uv wrapping
        self.texture = None

        # Rectangular bounds
        self.bounds = ()

        # Identity transform
        self.transform = Transform()

        # Mesh shading properties
        self.diffuse_color = diffuse_color
        self.specular_color = specular_color
        self.ka = ka
        self.kd = kd
        self.ks = ks
        self.ke = ke

    @staticmethod
    def from_stl(stl_path, texture, diffuse_color, specular_color, ka, kd, ks, ke):
        """Reads the stl file at stl_path and converts it to our own vertex list format"""

        # Use numpy-stl to read the STL file
        mesh = stl.mesh.Mesh.from_file(stl_path)

        verts = []
        faces = []
        normals = []
        vertex_normals = []

        # Initiate bounds
        min_x = mesh.vectors[0, 0, 0]
        min_y = mesh.vectors[0, 0, 1]
        min_z = mesh.vectors[0, 0, 2]
        max_x = mesh.vectors[0, 0, 0]
        max_y = mesh.vectors[0, 0, 1]
        max_z = mesh.vectors[0, 0, 2]

        index = 0
        for face in mesh.vectors:
            cur_face = []
            for vertex in face:
                # This checks to see if the vertex is already in our list, eliminating duplicates
                l = [v[0] == vertex[0] and v[1] == vertex[1] and v[2] == vertex[2] for v in verts]
                if any(l):
                    for i, val in enumerate(l):
                        if val:
                            index = i
                            break

                # If the vertex is not in the list, add  it
                else:
                    index = len(verts)
                    verts.append(Vector3.from_array(vertex))

                    # Update bounds
                    min_x = min(vertex[0], min_x)
                    min_y = min(vertex[1], min_y)
                    min_z = min(vertex[2], min_z)
                    max_x = min(vertex[0], max_x)
                    max_y = min(vertex[1], max_y)
                    max_z = min(vertex[2], max_z)

                cur_face.append(index)

            # Calculate the face normal
            # You could alternatively just grab the already computed normals from the STL file
            a = Vector3.from_array(verts[cur_face[0]])
            b = Vector3.from_array(verts[cur_face[1]])
            c = Vector3.from_array(verts[cur_face[2]])
            n = Vector3.cross(b - a, c - a)

            # Add face
            faces.append(cur_face)
            normals.append(n.normalized())

        for this_vertex in verts:
            this_faces = []
            for face_index, face in enumerate(faces):
                for vert in face:
                    if verts[vert] == this_vertex: this_faces.append(face_index)
            this_faces = np.array([normals[i] for i in this_faces])
            this_normal = sum(this_faces)
            this_normal = this_normal / np.linalg.norm(this_normal)
            vertex_normals.append(this_normal)

        uv_points = [[0.25, 0.05], [0.5, 0.05],
                     [0.05, 0.33], [0.25, 0.33], [0.5, 0.33], [0.75, 0.33], [1.0, 0.33],
                     [0.05, 0.67], [0.25, 0.67], [0.5, 0.67], [0.75, 0.67], [1.0, 0.67],
                     [0.25, 1.0], [0.5, 1.0]]
        uv_faces = [[0, 1, 4], [0, 4, 3],
                    [2, 3, 8], [2, 8, 7],
                    [3, 4, 9], [3, 9, 8],
                    [4, 5, 10], [4, 10, 9],
                    [5, 6, 11], [5, 11, 10],
                    [8, 9, 13], [8, 13, 12]]

        # Instantiate the mesh and add the components
        mesh = Mesh(diffuse_color, specular_color, ka, kd, ks, ke)
        mesh.verts = verts
        mesh.faces = faces
        mesh.normals = normals
        mesh.bounds = ((min_x, max_x), (min_y, max_y), (min_z, max_z))

        mesh.vertex_normals = vertex_normals

        mesh.uv_points = uv_points
        mesh.uv_faces = uv_faces
        mesh.texture = texture

        mesh.diffuse_color = diffuse_color
        mesh.specular_color = specular_color
        mesh.ka = ka
        mesh.kd = kd
        mesh.ks = ks
        mesh.ke = ke

        return mesh
