import matplotlib.pyplot as plt
import cartopy.crs as ccrs
import numpy as np
from matplotlib.patches import Rectangle


def plot_map(lats, lons, data=None, save_dir=None):
    fig = plt.figure()
    ax = plt.axes(projection = ccrs.PlateCarree())
    ax.coastlines()
    cmap = plt.get_cmap('viridis', 13)
    if data is not None :
        sp=ax.scatter(lons[:], lats[:], c=data[:], s=0.4, cmap=cmap, vmin=190, vmax=320)
        fig.colorbar(sp)
    else :
        blue_colors = plt.cm.Blues(np.linspace(0.25,1,len(lons)))
        sp=ax.scatter(lons[:], lats[:], s=9, c=blue_colors)

    ax.set_xlim(-180, 180)
    ax.set_ylim(-90, 90)
    if save_dir :
        plt.savefig(save_dir+"profile2701.png")
    else :
        plt.show()

def plot_selected_points(lats, lons, strdate, save_dir=None):
    fig = plt.figure()
    ax = plt.axes(projection = ccrs.PlateCarree())
    ax.coastlines(linewidth=0.5)
    ax.axhline(-20, linestyle='--', c='black')
    ax.axhline(20, linestyle='--', c='black')
    ax.axhline(-60, linestyle='--', c='black')
    ax.axhline(60, linestyle='--', c='black')
    ax.set_yticks([-60, -20, 20, 60])
    ax2 = ax.twinx()
    ax2.set_yticks([60, 20, -20, -60])
    markers = ["X", "d", "o", "s"]
    colors = ["springgreen", "gold", "peru", "darkturquoise"]

    for k in range(len(lons)):
        #if (int(strdate[k][:2])//3-1)==3:
        sp=ax.scatter(lons[k], lats[k], s=40, c=colors[int(strdate[k][:2])//3-1], edgecolors='black', marker=markers[int(strdate[k][4:])//6])

    legend_labels = {'X' : '00',
                     'd' : '06',
                     'o': '12',
                     's': '18',
                     "springgreen" : 'March',
                    "gold" : 'June',
                    "peru" : 'September',
                    "darkturquoise" : 'December'}
    
    custom_handles = [
        plt.scatter([-200], [-100], marker='X', color='k', alpha=0.4, label='X'),
        plt.scatter([-200], [-100], marker='d', color='k', alpha=0.4, label='d'),
        plt.scatter([-200], [-100], marker='o', color='k', alpha=0.4, label='o'),
        plt.scatter([-200], [-100], marker='s', color='k', alpha=0.4, label='s'),
        plt.scatter([-200], [-100], marker='o', color="springgreen", alpha=0.8, label='springgreen', edgecolors='black'),
        plt.scatter([-200], [-100], marker='o', color="gold", alpha=0.8, label='gold', edgecolors='black'),
        plt.scatter([-200], [-100], marker='o', color='peru', alpha=0.8, label='peru', edgecolors='black'),
        plt.scatter([-200], [-100], marker='o', color='darkturquoise', alpha=0.8, label='darkturquoise', edgecolors='black')
    ]

    plt.legend(
        handles=custom_handles,
        labels=[legend_labels[label.get_label()] for label in custom_handles],
        loc='upper left',
        title='Legend'
        )
    
    ax.set_xlim(-180, 180)
    ax.set_ylim(-90, 90)
    if save_dir :
        plt.savefig(save_dir+"profile2701.png")
    else :
        plt.show()
    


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


def plot_exp(P_profile, T_profile, Q_profile, rad, Bt, std_Bt=[]):
    
    _, (ax1, ax3) = plt.subplots(1, 2, gridspec_kw={'width_ratios': [3, 1]})
    ax4 = ax3.twiny()
    ax2 = ax1.twinx()

    ax3.plot(T_profile[1:105], P_profile[1:105], label='T', c='red', alpha=1)
    ax4.plot(Q_profile[1:105], P_profile[1:105], label='Q', c='blue', alpha=1)
    ax3.set_ylabel('Pression')
    ax3.set_xlabel('Temperature')
    ax4.set_xlabel('Spec. Humidity')
    ax3.yaxis.set_inverted(True)
    ax4.yaxis.set_inverted(True)

    #ax1.plot(rad, c='blue', alpha=0.7)
    ax2.plot(Bt, c='black')
    ax1.set_xlabel("Channel number")
    ax2.set_ylabel("Brillance temperature")
    ax1.set_ylabel("Rad")
    if std_Bt:
        ax2.plot([x+y for x,y in zip(Bt,std_Bt)], c='black', linestyle='dashed')
        ax2.plot([x-y for x,y in zip(Bt,std_Bt)], c='black', linestyle='dashed')

        ax2.plot([x+2*y for x,y in zip(Bt,std_Bt)], c='black', linestyle='dotted', alpha=0.5)
        ax2.plot([x-2*y for x,y in zip(Bt,std_Bt)], c='black', linestyle='dotted', alpha=0.5)


    ax1.add_patch(Rectangle((0, min(rad)), 2261, max(rad), facecolor="coral", alpha=0.2))
    ax1.add_patch(Rectangle((2261, min(rad)), 3160, max(rad), facecolor="cornflowerblue", alpha=0.2))
    ax1.add_patch(Rectangle((5421, min(rad)), 3040, max(rad), facecolor="yellow", alpha=0.2))

    ax1.grid(linestyle='dotted')
    ax3.grid(linestyle='dotted')
    ax2.set_ylim(200, 310)
    ax3.set_xlim(190, 310)
    ax4.set_xlim(-100, 18000)
    ax1.set_xticks(np.arange(0, 8500, 500))
    plt.show()

def plot_profile(P_profile, Q_profile, T_profile, title="", savedir=""):
    plt.rcParams['figure.figsize']= 7,12
    _, ax3 = plt.subplots()
    ax4 = ax3.twiny()
    ax3.plot(T_profile[1:105], P_profile[1:105], label='T', c="red", alpha=1)
    ax4.plot(Q_profile[1:105], P_profile[1:105], label='Q', c="blue", alpha=1)
    
    ax3.set_ylabel('Pression')
    ax3.set_xlabel('Temperature')
    ax4.set_xlabel('Spec. Humidity')
    ax3.yaxis.set_inverted(True)
    ax4.yaxis.set_inverted(True)
    ax3.set_xlim(175, 310)
    ax4.set_xlim(-4000, 25000)
    ax3.grid(linestyle='dotted')
    h1, l1 = ax3.get_legend_handles_labels()
    h2, l2 = ax4.get_legend_handles_labels()
    ax3.legend(h1+h2, l1+l2, loc=2)
    if title:
        plt.title(title)

    if savedir:
        plt.savefig(savedir)
        plt.close()
        print("figure saved somewhere")
    else :
        plt.show()




def plot_multiple_profiles(P_profiles, T_profiles, Q_profiles, mean_T, mean_Q, std_T, std_Q, median_T, median_Q):
    _, ax3 = plt.subplots()
    ax4 = ax3.twiny()
    blue_colors = plt.cm.Blues(np.linspace(0.25,1,len(P_profiles)))
    red_colors = plt.cm.Reds(np.linspace(0.25,1,len(P_profiles)))
    for k in range(len(P_profiles)):
        P_profile, T_profile, Q_profile = P_profiles[k], T_profiles[k], Q_profiles[k]
        ax3.plot(T_profile[1:105], P_profile[1:105], label='T', c=red_colors[k], alpha=1)
        #ax4.plot(Q_profile[1:105], P_profile[1:105], label='Q', c=blue_colors[k], alpha=1)
    ax3.plot(mean_T[1:105], P_profile[1:105], label='T mean', c='green')
    #ax4.plot(mean_Q[1:105], P_profile[1:105], label='Q mean', c='green')
    #ax3.plot(median_T[1:105], P_profile[1:105], label='T median', c='red', alpha=0.5)
    #ax4.plot(median_Q[1:105], P_profile[1:105], label='Q median', c='blue', alpha=0.5)

    ax3.plot([x+y for x,y in zip(mean_T[1:105],std_T[1:105])], P_profile[1:105], c='black', linestyle='dashed')
    ax3.plot([x-y for x,y in zip(mean_T[1:105],std_T[1:105])], P_profile[1:105], c='black', linestyle='dashed')
    #ax4.plot([x+y for x,y in zip(mean_Q[1:105],std_Q[1:105])], P_profile[1:105], c='black', linestyle='dashed')
    #ax4.plot([x-y for x,y in zip(mean_Q[1:105],std_Q[1:105])], P_profile[1:105], c='black', linestyle='dashed')
    ax3.plot([x+2*y for x,y in zip(mean_T[1:105],std_T[1:105])], P_profile[1:105], c='black', linestyle='dotted', alpha=0.5)
    ax3.plot([x-2*y for x,y in zip(mean_T[1:105],std_T[1:105])], P_profile[1:105], c='black', linestyle='dotted', alpha=0.5)
    #ax4.plot([x+2*y for x,y in zip(mean_Q[1:105],std_Q[1:105])], P_profile[1:105], c='black', linestyle='dotted', alpha=0.5)
    #ax4.plot([x-2*y for x,y in zip(mean_Q[1:105],std_Q[1:105])], P_profile[1:105], c='black', linestyle='dotted', alpha=0.5)
    
    
    ax3.set_ylabel('Pression')
    ax3.set_xlabel('Temperature')
    #ax4.set_xlabel('Spec. Humidity')
    ax3.yaxis.set_inverted(True)
    #ax4.yaxis.set_inverted(True)
    ax3.set_xlim(175, 310)
    #ax4.set_xlim(-4000, 25000)
    ax3.grid(linestyle='dotted')
    h1, l1 = ax3.get_legend_handles_labels()
    h2, l2 = ax4.get_legend_handles_labels()
    #ax3.legend(h1+h2, l1+l2, loc=2)

    plt.show()


def plot_multiple_specters(specters, mean_Bt):
    
    fig, axes = plt.subplots(len(specters)+1, 1)
    blue_colors = plt.cm.Blues(np.linspace(0.25,1,len(specters)))
    for k in range(len(specters)):
        Bt = specters[k]
        axes[k].plot(Bt, c=blue_colors[k])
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
    axes[-1].set_ylabel("Brillance temperature")
    fig.supylabel('Brilliance temperature')

    axes[-1].set_xticks(np.arange(0, 8500, 500))
    plt.show()

def plot_comparison(specter1, specter2, nom1, nom2):
    fig, ax = plt.subplots()
    #ax.plot(specter1, c='black')
    ax.plot([specter1[k] - specter2[k] for k in range(len(specter1))], c='black')
    ax.axhline(0, linestyle='--')

    ax.add_patch(Rectangle((0, -100), 2261, 200, facecolor="coral", alpha=0.2))
    ax.add_patch(Rectangle((2261, -100), 3160, 200, facecolor="cornflowerblue", alpha=0.2))
    ax.add_patch(Rectangle((5421, -100), 3040, 200, facecolor="yellow", alpha=0.2))
    #ax.set_ylim((-1, 1))
    
    ax.grid(linestyle='dotted')
    ax.set_ylabel("Brilliance temperature")
    ax.set_xlabel("Channel number")
    plt.title(f"Difference profile entre {nom1} et {nom2} ({nom1} - {nom2})")
    plt.show()


def plot_profile_comparison(T_1, Q_1, T_2, Q_2, stdT1, stdQ1, stdT2, stdQ2, P_profile, nom1, nom2):
    _, ax3 = plt.subplots()
    ax4 = ax3.twiny()
    ax3.plot(T_1[1:105], P_profile[1:105], label='T', c='red', alpha=0.6)
    ax4.plot(Q_1[1:105], P_profile[1:105], label='Q', c='blue', alpha=0.6)
    ax3.plot([x+y for x,y in zip(T_1[1:105],stdT1[1:105])], P_profile[1:105], c='black', linestyle='dashed')
    ax3.plot([x-y for x,y in zip(T_1[1:105],stdT1[1:105])], P_profile[1:105], c='black', linestyle='dashed')
    ax4.plot([x+y for x,y in zip(Q_1[1:105],stdQ1[1:105])], P_profile[1:105], c='black', linestyle='dashed')
    ax4.plot([x-y for x,y in zip(Q_1[1:105],stdQ1[1:105])], P_profile[1:105], c='black', linestyle='dashed')
    ax3.plot([x+2*y for x,y in zip(T_1[1:105],stdT1[1:105])], P_profile[1:105], c='black', linestyle='dotted', alpha=0.5)
    ax3.plot([x-2*y for x,y in zip(T_1[1:105],stdT1[1:105])], P_profile[1:105], c='black', linestyle='dotted', alpha=0.5)
    ax4.plot([x+2*y for x,y in zip(Q_1[1:105],stdQ1[1:105])], P_profile[1:105], c='black', linestyle='dotted', alpha=0.5)
    ax4.plot([x-2*y for x,y in zip(Q_1[1:105],stdQ1[1:105])], P_profile[1:105], c='black', linestyle='dotted', alpha=0.5)

    ax3.plot(T_2[1:105], P_profile[1:105], label='T', c='red')
    ax4.plot(Q_2[1:105], P_profile[1:105], label='Q', c='blue')

    ax3.set_ylabel('Pression')
    ax3.set_xlabel('Temperature')
    ax4.set_xlabel('Spec. Humidity')
    ax3.yaxis.set_inverted(True)
    ax4.yaxis.set_inverted(True)
    ax3.grid(linestyle='dotted')
    plt.show()
