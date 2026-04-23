import numpy as np

cwd = '/cnrm/obs/data1/messagerj/NO_SAVE/vortex/arpege/4dvarfr/OPER/20250629T0000A/forecast/'


def read_coefs(cwd):
    ### The coefficients being the same for every time in ARPEGE, there is only one file to read and save 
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


def get_pressure_profile(surfpression_file, coordinates):    
    surfpression = surfpression_file[coordinates[0], coordinates[1]]
    s0_p = np.exp(surfpression)
    A, B = read_coefs(cwd)
    pression = [(A[k] + B[k]*s0_p)*0.01 for k in range(len(A))]
    return pression


