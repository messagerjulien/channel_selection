import matplotlib.pyplot as plt
import cartopy.crs as ccrs
import numpy as np
from matplotlib.patches import Rectangle
from matplotlib.ticker import FormatStrFormatter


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
    ax.axvline(-120, linestyle='--', c='black', linewidth=0.5)
    ax.axvline(-60, linestyle='--', c='black', linewidth=0.5)
    ax.axvline(0, linestyle='--', c='black', linewidth=0.5)
    ax.axvline(60, linestyle='--', c='black', linewidth=0.5)
    ax.axvline(120, linestyle='--', c='black', linewidth=0.5)


    ax.set_xticks([-120, -60, 0, 60, 120])
    ax.set_yticks([-60, -20, 20, 60])
    plt.gca().xaxis.set_major_formatter(FormatStrFormatter('%d°'))
    plt.gca().yaxis.set_major_formatter(FormatStrFormatter('%d°'))
    ax2 = ax.twinx()
    ax2.set_yticks([60, 20, -20, -60])
    ax.tick_params(axis='both', which='major', labelsize=16)
    markers = ["X", "d", "o", "s"]
    colors = ["springgreen", "gold", "peru", "dodgerblue"]

    for k in range(len(lons)):
        #if (int(strdate[k][:2])//3-1)==3:
        sp=ax.scatter(lons[k], lats[k], s=50, c=colors[int(strdate[k][:2])//3-1], edgecolors='black', marker=markers[int(strdate[k][4:])//6])

    legend_labels = {'X' : '00',
                     'd' : '06',
                     'o': '12',
                     's': '18',
                     "springgreen" : 'March',
                    "gold" : 'June',
                    "peru" : 'September',
                    "dodgerblue" : 'December'}
    
    custom_handles = [
        plt.scatter([-200], [-100], marker='X', color='k', alpha=0.4, label='X'),
        plt.scatter([-200], [-100], marker='d', color='k', alpha=0.4, label='d'),
        plt.scatter([-200], [-100], marker='o', color='k', alpha=0.4, label='o'),
        plt.scatter([-200], [-100], marker='s', color='k', alpha=0.4, label='s'),
        plt.scatter([-200], [-100], marker='o', color="springgreen", alpha=0.8, label='springgreen', edgecolors='black'),
        plt.scatter([-200], [-100], marker='o', color="gold", alpha=0.8, label='gold', edgecolors='black'),
        plt.scatter([-200], [-100], marker='o', color='peru', alpha=0.8, label='peru', edgecolors='black'),
        plt.scatter([-200], [-100], marker='o', color='dodgerblue', alpha=0.8, label='dodgerblue', edgecolors='black')
    ]

    plt.legend(
        handles=custom_handles,
        labels=[legend_labels[label.get_label()] for label in custom_handles],
        loc='upper left',
        title='Legend',
        prop={'size': 10}
        )
    
    ax.set_xlim(-180, 180)
    ax.set_ylim(-90, 90)
    if save_dir :
        plt.savefig(save_dir+"profile2701.png")
    else :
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

    ax1.plot(rad, c='blue', alpha=0.3)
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
    ax1.set_xticks(np.arange(0, 17000, 500))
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


def plot_multiple_profiles(P_profiles, T_profiles, Q_profiles, mean_T, mean_Q, std_T, std_Q):
    _, (ax3, ax4) = plt.subplots(1, 2)
    #ax4 = ax3.twiny()
    blue_colors = plt.cm.Blues(np.linspace(0.25,1,len(P_profiles)))
    red_colors = plt.cm.Reds(np.linspace(0.25,1,len(P_profiles)))
    for k in range(len(P_profiles)):
        P_profile, T_profile, Q_profile = P_profiles[k], T_profiles[k], Q_profiles[k]
        ax3.plot(T_profile[1:105], P_profile[1:105], label='T', c=red_colors[k], alpha=1)
        ax4.plot(Q_profile[1:105], P_profile[1:105], label='Q', c=blue_colors[k], alpha=1)
    ax3.plot(mean_T[1:105], P_profile[1:105], label='T mean', c='yellow', linewidth=4)
    ax4.plot(mean_Q[1:105], P_profile[1:105], label='Q mean', c='yellow', linewidth=4)

    
    ax3.plot([x+y for x,y in zip(mean_T[1:105],std_T[1:105])], P_profile[1:105], c='yellow', linestyle='dashed', linewidth=2.6)
    ax3.plot([x-y for x,y in zip(mean_T[1:105],std_T[1:105])], P_profile[1:105], c='yellow', linestyle='dashed', linewidth=2.6)
    ax4.plot([x+y for x,y in zip(mean_Q[1:105],std_Q[1:105])], P_profile[1:105], c='yellow', linestyle='dashed', linewidth=2.6)
    ax4.plot([x-y for x,y in zip(mean_Q[1:105],std_Q[1:105])], P_profile[1:105], c='yellow', linestyle='dashed', linewidth=2.6)
    """
    ax3.plot([x+2*y for x,y in zip(mean_T[1:105],std_T[1:105])], P_profile[1:105], c='black', linestyle='dotted', alpha=0.5)
    ax3.plot([x-2*y for x,y in zip(mean_T[1:105],std_T[1:105])], P_profile[1:105], c='black', linestyle='dotted', alpha=0.5)
    ax4.plot([x+2*y for x,y in zip(mean_Q[1:105],std_Q[1:105])], P_profile[1:105], c='black', linestyle='dotted', alpha=0.5)
    ax4.plot([x-2*y for x,y in zip(mean_Q[1:105],std_Q[1:105])], P_profile[1:105], c='black', linestyle='dotted', alpha=0.5)
    """
    ax3.set_ylabel('Pression (hPa)', fontsize=16)
    ax4.set_ylabel('Pression (hPa)', fontsize=16)
    ax3.set_xlabel('Temperature (K)', fontsize=16)
    ax4.set_xlabel('Spec. Humidity (ppmv)', fontsize=16)
    ax3.yaxis.set_inverted(True)
    ax4.yaxis.set_inverted(True)
    ax3.set_xlim(175, 310)
    ax4.set_xlim(-4000, 25000)
    ax3.grid(linestyle='dotted')
    ax4.grid(linestyle='dotted')
    ax3.tick_params(axis='both', which='major', labelsize=16)
    ax4.tick_params(axis='both', which='major', labelsize=16)
    h1, l1 = ax3.get_legend_handles_labels()
    h2, l2 = ax4.get_legend_handles_labels()

    plt.show()

def plot_weight_functions(P_profile, weight_functions):
    for k in range(len(weight_functions)):
        plt.plot(weight_functions[k], P_profile.values[0][1:-1], alpha=1)
    plt.gca().invert_yaxis()
    plt.show()


def plot_specter(specter, varname, lim):
    fig, ax = plt.subplots()
    ax.plot(specter, c='black')
    pic = max(specter)
    #ax.axhline(pic, linestyle=':')
    ax.axhline(0, linestyle='--')
    ax.add_patch(Rectangle((0, -100), 2261*2-1, 200, facecolor="coral", alpha=0.2))
    ax.add_patch(Rectangle((2261*2-1, -100), 3160*2-1, 200, facecolor="cornflowerblue", alpha=0.2))
    ax.add_patch(Rectangle((5421*2-1, -100), 3040*2-1, 200, facecolor="yellow", alpha=0.2))
    ax.grid(linestyle='dotted')
    ax.set_ylabel("Standard deviation")
    ax.set_xlabel("Channel number")
    ax.set_ylim(min(lim), max(lim))
    #plt.title("Std des différences (Std(+10% - No Modif))")
    plt.show()

def plot_specter_max(specter, varname, lim, ind, maxxes, iasing=False):
    fig, ax = plt.subplots()
    ax.plot(specter, c='black')
    for k in range(len(ind)):
        ax.axvline(ind[k], c='red')
    #pic = max(specter)
    #ax.axhline(pic, linestyle=':')
    #ax.axhline(0, linestyle='--')
    #ax.scatter(ind, maxxes, c='red', s=10)
    if iasing:
        ax.add_patch(Rectangle((0, -100), 2261*2-1, 400, facecolor="coral", alpha=0.2))
        ax.add_patch(Rectangle((2261*2-1, -100), 3160*2-1, 400, facecolor="cornflowerblue", alpha=0.2))
        ax.add_patch(Rectangle((5421*2-1, -100), 3040*2-1, 400, facecolor="yellow", alpha=0.2))
    else :
        ax.add_patch(Rectangle((0, -100), 2261, 400, facecolor="coral", alpha=0.2))
        ax.add_patch(Rectangle((2261, -100), 3160, 400, facecolor="cornflowerblue", alpha=0.2))
        ax.add_patch(Rectangle((5421, -100), 3040, 400, facecolor="yellow", alpha=0.2))
    ax.grid(linestyle='dotted')
    ax.set_ylabel(varname)
    ax.set_xlabel("Channel number")
    ax.set_ylim(min(lim), max(lim))
    plt.xticks(ind)
    plt.title(f"ind")
    plt.show()


def plot_multiple_specters(specter_iasi, specter_iasing, std_iasi, std_iasing):
    
    fig, axes = plt.subplots(2, 2)
    blue_colors = plt.cm.Blues(np.linspace(0.25,1,2))
    axes[0][0].set_title("IASI")
    #axes[0][0].set_title("Mean of simulated specters")
    axes[0][1].set_title("IASI-NG")
    #axes[0][1].set_title("Mean of simulated specters")
    #axes[1][0].set_title("Standard deviation of simulated specters")
    #axes[1][1].set_title("Standard deviation of simulated specters")

    axes[0][0].plot(specter_iasi, c=blue_colors[-1])
    axes[0][0].add_patch(Rectangle((0, min(specter_iasi)), 2261, max(specter_iasi)-min(specter_iasi), facecolor="coral", alpha=0.2))
    axes[0][0].add_patch(Rectangle((2261, min(specter_iasi)), 3160, max(specter_iasi)-min(specter_iasi), facecolor="cornflowerblue", alpha=0.2))
    axes[0][0].add_patch(Rectangle((5421, min(specter_iasi)), 3040, max(specter_iasi)-min(specter_iasi), facecolor="yellow", alpha=0.2))
    axes[0][0].grid(linestyle='dotted')
    axes[0][0].set_xticks(np.arange(0, 8500, 1000))
    axes[0][0].set_ylim(200, 300)

    axes[1][0].plot(std_iasi, c=blue_colors[-1])
    axes[1][0].add_patch(Rectangle((0, 0), 2261, 8, facecolor="coral", alpha=0.2))
    axes[1][0].add_patch(Rectangle((2261, 0), 3160, 8, facecolor="cornflowerblue", alpha=0.2))
    axes[1][0].add_patch(Rectangle((5421, 0), 3040, 8, facecolor="yellow", alpha=0.2))
    axes[1][0].grid(linestyle='dotted')
    axes[1][0].set_xticks(np.arange(0, 8500, 1000))
    axes[1][0].set_ylim(0, 8)


    axes[0][1].plot(specter_iasing, c=blue_colors[-1])
    axes[0][1].add_patch(Rectangle((0, min(specter_iasing)), 2261*2-1, max(specter_iasing)-min(specter_iasing), facecolor="coral", alpha=0.2))
    axes[0][1].add_patch(Rectangle((2261*2-1, min(specter_iasing)), 3160*2-1, max(specter_iasing)-min(specter_iasing), facecolor="cornflowerblue", alpha=0.2))
    axes[0][1].add_patch(Rectangle((5421*2-1, min(specter_iasing)), 3040*2-1, max(specter_iasing)-min(specter_iasing), facecolor="yellow", alpha=0.2))
    axes[0][1].grid(linestyle='dotted')
    axes[0][1].set_ylim(200, 300)

    axes[1][1].plot(std_iasing, c=blue_colors[-1])
    axes[1][1].add_patch(Rectangle((0, 0), 2261*2-1, 8, facecolor="coral", alpha=0.2))
    axes[1][1].add_patch(Rectangle((2261*2-1, 0), 3160*2-1, 8, facecolor="cornflowerblue", alpha=0.2))
    axes[1][1].add_patch(Rectangle((5421*2-1, 0), 3040*2-1, 8, facecolor="yellow", alpha=0.2))
    axes[1][1].grid(linestyle='dotted')
    axes[1][1].set_ylim(0, 8)

    axes[0][0].set_xlabel("Channel number", fontsize=13)
    axes[1][0].set_xlabel("Channel number", fontsize=13)
    axes[0][1].set_xlabel("Channel number", fontsize=13)
    axes[1][1].set_xlabel("Channel number", fontsize=13)
    axes[0][0].set_ylabel("Mean of brightness temperature (K)", fontsize=12)
    axes[0][1].set_ylabel("Mean of brightness temperature (K)", fontsize=12)
    axes[1][0].set_ylabel("Standard deviation of brightness temperature (K)", fontsize=12)
    axes[1][1].set_ylabel("Standard deviation of brightness temperature (K)", fontsize=12)

    axes[0][0].tick_params(axis='both', which='major', labelsize=14)
    axes[1][0].tick_params(axis='both', which='major', labelsize=14)
    axes[0][1].tick_params(axis='both', which='major', labelsize=14)
    axes[1][1].tick_params(axis='both', which='major', labelsize=14)

    axes[0][0].set_xlim([2261, 5421])
    axes[1][0].set_xlim([2261, 5421])
    axes[0][1].set_xlim([2261*2-1, 5421*2-1])
    axes[1][1].set_xlim([2261*2-1, 5421*2-1])

    #axes[1][1].set_xticks(np.arange(0, 17000, 1000))
    plt.show()


def plot_comparison(specter1, specter2, nom1, nom2, var=""):
    fig, ax = plt.subplots()
    ax.plot([specter2[k] - specter1[k] for k in range(len(specter1))], c='black')
    ax.axhline(0, linestyle='--')

    ax.add_patch(Rectangle((0, -100), 2261, 200, facecolor="coral", alpha=0.2))
    ax.add_patch(Rectangle((2261, -100), 3160, 200, facecolor="cornflowerblue", alpha=0.2))
    ax.add_patch(Rectangle((5421, -100), 3040, 200, facecolor="yellow", alpha=0.2))
    ax.set_ylim((-1.0, 0))
    
    ax.grid(linestyle='dotted')
    ax.set_ylabel(var)
    ax.set_xlabel("Channel number")
    plt.title(f"Difference entre {nom1} et {nom2} ({nom2} - {nom1})")
    plt.show()

def plot_largest_channels(dict_largest):
    plt.bar([str(list(dict_largest.keys())[k]) for k in range(len(dict_largest))], dict_largest.values())
    plt.show()

"""def plot_combined_histogram(specter, dict_largest, namefile, P_profile, weight_functions, chan_min, chan_max):
    fig, (ax1, ax3) = plt.subplots(1,2, gridspec_kw={'width_ratios': [5, 1]})
    ax2 = ax1.twinx()
    axup = ax1.twiny()

    ax1.add_patch(Rectangle((chan_min,float(min(specter))-10.), chan_max-chan_min, float(max(specter)-min(specter))+10., facecolor="cornflowerblue", alpha=0.2))
    ax1.plot(specter, c='black', alpha=0.6)
    ax2.bar([list(dict_largest.keys())[k]for k in range(len(dict_largest))], dict_largest.values(), color='red', width=6., alpha=0.8)
    #for k in range(len(dict_largest)):
    #    ax2.axvline(ind[k], c='red')
    for k in list(weight_functions.keys()):
        ax3.plot(weight_functions[k], P_profile[1:-1], alpha=1, label=k)#[1:-1]
    ax3.legend(bbox_to_anchor=(1.04, 1), fontsize=7)
    axup.set_xlim((chan_min, chan_max))
    ax1.set_xlim((chan_min, chan_max))
    ax1.set_ylim((min(specter), max(specter)))
    ax2.set_ylim((0, 228))
    ax3.invert_yaxis()
    key_list = [list(dict_largest.keys())[k]for k in range(len(dict_largest))]
    axup.set_xticks(key_list, labels=key_list, rotation=60)
    ax1.set_ylabel("Mean of brightness temperature (K)", fontsize=12)
    ax2.set_ylabel("Frequency of selection")
    ax1.set_xlabel("Channel number")
    fig.set_figheight(6)
    fig.set_figwidth(25)
    plt.savefig(f'storage/chan_selection_outputs/{namefile}.png')"""

def plot_combined_histogram(specter, dict_largest, namefile, P_profile, weight_functions, chan_min, chan_max):
    fig, (ax1, ax3) = plt.subplots(1,2, gridspec_kw={'width_ratios': [5, 1]})
    ax2 = ax1.twinx()
    axup = ax1.twiny()

    ax1.add_patch(Rectangle((chan_min,float(min(specter)[0])-30.), chan_max-chan_min, float(max(specter)[0]-min(specter)[0])+30., facecolor="cornflowerblue", alpha=0.1))
    ax1.plot(specter, c='black', alpha=0.6)

    channels = list(dict_largest.keys())
    columns = list(next(iter(dict_largest.values())).keys())
    bottom = [0] * len(channels)
    colors = plt.cm.tab10.colors

    for i, col in enumerate(columns):
        col_values = [dict_largest[channel][col] for channel in channels]
        ax2.bar(
            x=channels,
            height=col_values,
            width=12.0,
            alpha=0.8,
            color=colors[i % len(colors)],
            bottom=bottom,
            label=col
        )
        bottom = [b + h for b, h in zip(bottom, col_values)]
    handles, labels = ax2.get_legend_handles_labels()
    ax2.legend(handles[::-1], labels[::-1], loc='upper right', bbox_to_anchor=(-0.06, 1))

    for k in list(weight_functions.keys()):
        color=colors[dict_largest[k].index.get_loc(dict_largest[k].idxmax()) % len(colors)]
        ax3.plot(weight_functions[k], P_profile[1:-1], alpha=1, label=k, c=color)#[1:-1]
    ax3.legend(bbox_to_anchor=(1.04, 1), fontsize=7)
    axup.set_xlim((chan_min, chan_max))
    ax1.set_xlim((chan_min, chan_max))
    ax1.set_ylim((min(specter)-25, max(specter)))
    ax2.set_ylim((0, 228))
    ax3.invert_yaxis()
    key_list = [list(dict_largest.keys())[k]for k in range(len(dict_largest))]
    #axup.set_xticks(key_list, labels=key_list, rotation=60)
    ax1.set_ylabel("Mean of brightness temperature (K)", fontsize=18)
    ax2.set_ylabel("Frequency of selection", fontsize=18)
    ax1.set_xlabel("Channel number", fontsize=18)
    fig.set_figheight(6)
    fig.set_figwidth(25)
    plt.savefig(f'storage/chan_selection_outputs/{namefile}.png')
