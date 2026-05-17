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


#Creates a deformed cantilever given tip deflection.
def create_cantilever_mesh(lamella_length, 
                           lamella_width, 
                           lamella_thickness, 
                           mu_r, 
                           tip_deflection=0.0,
                           n_segments=40):
    nx = n_segments + 1
    ny = 3  # width segments (can increase for more accuracy)
    
    vertices = []
    faces = []
    

    dx = lamella_length / n_segments
    dy = lamella_width / (ny - 1)

    vertex_idx = 0
    vertex_map = {}

    for i in range(nx):
        x = i * dx 
        y_deflect = cantilever_deflection(x, lamella_length, tip_deflection)
        #We need to find the slope to know the orientation of the face later 




#Pseudo-code :
## Video tape the plucking process to actually measure cantilever beam motion properties.
## We use openCV to track the tip of the lamellae in different motions from 
###>"very soft pluck"
###>"soft pluck"
###>"normal pluck"
###>"strong pluck"
#This could be done live also.
#Also will enable us to test our model vs. actuall hall data.

