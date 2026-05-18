import magpylib as magpy
from magpylib_material_response import Magnetization
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

# Lamellae parameters
lamella_length = 84 #mm from clamp to free end 
lamella_width = 3.175
lamella_thickness = 1.5875
mu_r_steel = 2000 #placeholder value. Will need to calculate/measure later.
sensor_x_from_clamp = 84
sensor_z_from_lamellae = 17 

#Helpers
def cantilever_deflection(x, L, tip_deflection):
    x = np.asarray(x, dtype=float)
    xi = x / L
    return tip_deflection * (1.5 * xi**2 - 0.5 * xi**3)


def cantilever_slope(x, L, tip_deflection):
    x = np.asarray(x, dtype=float)
    xi = x / L
    return (tip_deflection / L) * (3.0 * xi - 1.5 * xi**2)

def cantilever_centerline(L, y_gap, tip_deflection, n_segments):
    x = np.linspace(0.0, L, n_segments+1)
    y = y_gap + cantilever_deflection(x, L, tip_deflection)

    dydx = cantilever_slope(x, L, tip_deflection) 
    theta = np.arctan(dydx)

    normal_x = -np.sin(theta)
    normal_y =  np.cos(theta)

    return x, y, theta, normal_x, normal_y


def generate_cantilever_vertices(
    lamella_length,
    lamella_width,
    lamella_thickness,
    z_gap,
    tip_deflection,
    n_segments=40,
    n_width=3,
):
    x_centers, z_centers, theta, normal_x, normal_z = cantilever_centerline(
        lamella_length,
        z_gap,
        tip_deflection,
        n_segments
    )

    nx = n_segments + 1
    ny = n_width

    # width coordinates
    y_coords = np.linspace(
        -lamella_width / 2.0,
         lamella_width / 2.0,
         ny
    )

    # thickness offsets: bottom, top
    t_offsets = np.array([
        -lamella_thickness / 2.0,
         lamella_thickness / 2.0
    ])

    vertices_grid = np.zeros((nx, ny, 2, 3), dtype=float)

    # x coordinate:
    # centerline x plus thickness offset along local normal x
    vertices_grid[:, :, :, 0] = (
        x_centers[:, None, None]
        + normal_x[:, None, None] * t_offsets[None, None, :]
    )

    # y coordinate:
    # just spread across width
    vertices_grid[:, :, :, 1] = y_coords[None, :, None]

    # z coordinate:
    # centerline z plus thickness offset along local normal z
    vertices_grid[:, :, :, 2] = (
        z_centers[:, None, None]
        + normal_z[:, None, None] * t_offsets[None, None, :]
    )

    vertices = vertices_grid.reshape(-1, 3)

    return vertices, vertices_grid.shape



def add_quad(faces, a, b, c, d):
    faces.append([a, b, c])
    faces.append([b, d, c])


def generate_cantilever_faces(n_segments, n_width):
    nx = n_segments + 1
    ny = n_width
    faces = []
    
    # This is just to get the flat vertex index
    def v(i, j, k):
        return (i * ny * 2) + (j * 2) + k

    # bottom and top surfaces
    for i in range(n_segments):
        for j in range(ny - 1):
            # bottom k=0
            add_quad(
                faces,
                v(i,     j,     0),
                v(i + 1, j,     0),
                v(i,     j + 1, 0),
                v(i + 1, j + 1, 0),
            )

            # top k=1
            add_quad(
                faces,
                v(i,     j,     1),
                v(i,     j + 1, 1),
                v(i + 1, j,     1),
                v(i + 1, j + 1, 1),
            )

    # side surfaces along width edges
    for i in range(n_segments):
        for j in [0, ny - 1]:
            add_quad(
                faces,
                v(i,     j, 0),
                v(i + 1, j, 0),
                v(i,     j, 1),
                v(i + 1, j, 1),
            )

    # clamp face at i=0
    i = 0
    for j in range(ny - 1):
        add_quad(
            faces,
            v(i, j,     0),
            v(i, j + 1, 0),
            v(i, j,     1),
            v(i, j + 1, 1),
        )

    # free-end face at i=nx-1
    i = nx - 1
    for j in range(ny - 1):
        add_quad(
            faces,
            v(i, j,     0),
            v(i, j,     1),
            v(i, j + 1, 0),
            v(i, j + 1, 1),
        )

    return np.array(faces, dtype=int)


#Creates a deformed cantilever given tip deflection.
def create_cantilever_mesh(
    lamella_length,
    lamella_width,
    lamella_thickness,
    mu_r,
    z_gap,
    tip_deflection=0.0,
    n_segments=40,
    n_width=3,
    M_s=1.5e6,
):
    vertices, _ = generate_cantilever_vertices(
        lamella_length=lamella_length,
        lamella_width=lamella_width,
        lamella_thickness=lamella_thickness,
        z_gap=z_gap,
        tip_deflection=tip_deflection,
        n_segments=n_segments,
        n_width=n_width,
    )

    faces = generate_cantilever_faces(
        n_segments=n_segments,
        n_width=n_width,
    )

    mesh = magpy.magnet.TriangularMesh(
        magnetization=Magnetization(mu_r=mu_r, M_s=M_s),
        vertices=vertices,
        faces=faces,
        position=(0, 0, 0),
    )

    return mesh
#Pseudo-code :
## Video tape the plucking process to actually measure cantilever beam motion properties.
## We use openCV to track the tip of the lamellae in different motions from 
###>"very soft pluck"
###>"soft pluck"
###>"normal pluck"
###>"strong pluck"
#This could be done live also.
#Also will enable us to test our model vs. actuall hall data.


#OpenCV thing
#TODO
