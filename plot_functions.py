import matplotlib.pyplot as plt
import cartopy.crs as ccrs
import numpy as np
from matplotlib.patches import Rectangle

def map_plot(lats, lons, data, save=False):
    fig = plt.figure()
    ax = plt.axes(projection = ccrs.PlateCarree())
    ax.coastlines()
    cmap = plt.get_cmap('viridis', 13)
    sp=ax.scatter(lons[:], lats[:], c=data[:], s=0.4, cmap=cmap, vmin=190, vmax=320)
    fig.colorbar(sp)
    if save :
        plt.savefig("profile2701.png")
    else :
        plt.show()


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


def plot_vertical(cwd, pression, temp_profile, humi_profile):

    Q_profile = np.loadtxt(cwd+humi_profile)
    T_profile = np.loadtxt(cwd+temp_profile)
    P_profile = np.loadtxt(cwd+pression)

    _, ax1 = plt.subplots()
    ax2 =ax1.twiny()
    ax1.plot(T_profile, P_profile, label='T', c='red')
    ax2.plot(Q_profile, P_profile[:-1], label='Q', c='blue')
    ax1.set_ylabel('Temperature')
    ax2.set_ylabel('Spec. Humidity')
    plt.gca().invert_yaxis()
    ax1.grid()
    plt.show()


def plot_exp(P_profile, T_profile, Q_profile, rad, Bt):
    
    _, (ax1, ax3) = plt.subplots(1, 2, gridspec_kw={'width_ratios': [3, 1]})
    ax4 = ax3.twiny()
    ax2 = ax1.twinx()

    ax3.plot(T_profile[4:105], P_profile[4:105], label='T', c='red', alpha=0.4)
    ax4.plot(Q_profile[4:105], P_profile[4:105], label='Q', c='blue', alpha=0.4)
    ax3.set_ylabel('Pression')
    ax3.set_xlabel('Temperature')
    ax4.set_xlabel('Spec. Humidity')
    ax3.yaxis.set_inverted(True)
    ax4.yaxis.set_inverted(True)

    ax1.plot(rad, c='blue', alpha=0.7)
    ax2.plot(Bt, c='black')
    ax1.set_xlabel("Channel number")
    ax2.set_ylabel("Brillance temperature")
    ax1.set_ylabel("Rad")

    ax1.add_patch(Rectangle((0, min(rad)), 2261, max(rad), facecolor="coral", alpha=0.2))
    ax1.add_patch(Rectangle((2261, min(rad)), 3160, max(rad), facecolor="cornflowerblue", alpha=0.2))
    ax1.add_patch(Rectangle((5421, min(rad)), 3040, max(rad), facecolor="yellow", alpha=0.2))

    ax1.grid(linestyle='dotted')
    ax3.grid(linestyle='dotted')
    ax1.set_xticks(np.arange(0, 8500, 500))
    plt.show()


def plot_multiple_profiles(stocklist, mean_T, mean_Q):
    _, ax3 = plt.subplots()
    ax4 = ax3.twiny()
    
    for k in range(len(stocklist)):
        P_profile, T_profile, Q_profile, rad, Bt = stocklist[k]
        ax3.plot(T_profile[4:105], P_profile[4:105], label='T', c='red', alpha=0.2)
        ax4.plot(Q_profile[4:105], P_profile[4:105], label='Q', c='blue', alpha=0.2)
    ax3.plot(mean_T[4:105], P_profile[4:105], label='T', c='red')
    ax4.plot(mean_Q[4:105], P_profile[4:105], label='Q', c='blue')
    
    ax3.set_ylabel('Pression')
    ax3.set_xlabel('Temperature')
    ax4.set_xlabel('Spec. Humidity')
    ax3.yaxis.set_inverted(True)
    ax4.yaxis.set_inverted(True)
    ax3.grid(linestyle='dotted')
    plt.show()

def plot_multiple_specters(stocklist, mean_Bt):
    
    fig, axes = plt.subplots(len(stocklist)+1, 1)
    for k in range(len(stocklist)):
        _, _, _, _, Bt = stocklist[k]
        axes[k].plot(Bt, c='black')
        axes[k].add_patch(Rectangle((0, min(Bt)), 2261, max(Bt)-min(Bt), facecolor="coral", alpha=0.2))
        axes[k].add_patch(Rectangle((2261, min(Bt)), 3160, max(Bt)-min(Bt), facecolor="cornflowerblue", alpha=0.2))
        axes[k].add_patch(Rectangle((5421, min(Bt)), 3040, max(Bt)-min(Bt), facecolor="yellow", alpha=0.2))
        axes[k].grid(linestyle='dotted')

    axes[-1].plot(mean_Bt, c='black')
    axes[-1].add_patch(Rectangle((0, min(Bt)), 2261, max(Bt)-min(Bt), facecolor="coral", alpha=0.2))
    axes[-1].add_patch(Rectangle((2261, min(Bt)), 3160, max(Bt)-min(Bt), facecolor="cornflowerblue", alpha=0.2))
    axes[-1].add_patch(Rectangle((5421, min(Bt)), 3040, max(Bt)-min(Bt), facecolor="yellow", alpha=0.2))
    axes[-1].grid(linestyle='dotted')

    axes[-1].set_xlabel("Channel number")
    #axes[-1].set_ylabel("Brillance temperature")
    fig.supylabel('Brilliance temperature')

    axes[-1].set_xticks(np.arange(0, 8500, 500))
    plt.show()

