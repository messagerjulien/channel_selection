import epygram
import numpy as np
from pathlib import Path

cwd = '/cnrm/obs/data1/messagerj/NO_SAVE/vortex/arpege/4dvarfr/OPER/20250629T0000A/forecast/'
def convert_coefs(cwd):
    with open(cwd+'hybrid_pressure_coefficients_ARP.txt', 'r') as myfile :
        lines = myfile.readlines()

    coefs_a = []
    coefs_b = []

    for i, line in enumerate(lines) :
        elements = line.strip().split()
        if i < 100 :
            coef_a, coef_b = float(elements[3]), float(elements[7])
        else :
            coef_a, coef_b = float(elements[2]), float(elements[5])

        coefs_a.append(coef_a)
        coefs_b.append(coef_b)
    return coefs_a, coefs_b



fa_dir = Path("/cnrm/obs/data1/messagerj/NO_SAVE/vortex/arpege/4dvarfr/OPER/20250629T0600A/forecast/")
file = fa_dir/"SURFPRESSION.txt"
coordinates = [1359, 1552]
def old_get_pressure_profile(file, coordinates): 
    #lui marche   
    surfpression_data = np.loadtxt(file)
    surfpression = surfpression_data[coordinates]
    s0_p = np.exp(surfpression)
    A, B = convert_coefs(cwd)
    pression = [(A[k] + B[k]*s0_p)*0.01 for k in range(len(A))]
    np.savetxt(fa_dir/"profile_indian_PRESSION.txt", pression)
    print("profile saved")
    print(max(pression))

def get_pressure_profile(surfpression_file, coordinates):    
    surfpression = surfpression_file[coordinates[0], coordinates[1]]
    s0_p = np.exp(surfpression)
    A, B = convert_coefs(cwd)
    pression = [(A[k] + B[k]*s0_p)*0.01 for k in range(len(A))]
    print(pression)
    return pression


