# -*- coding: utf-8 -*-

import os 
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import geopandas

# Sobol results from the synthetic ensembles are available at the MSDLive repository: https://data.msdlive.org/records/qdfq8-q9q63
# MLP_generated_shortages. These are outputs from Step 4 of the Workflow 

# Change to folder with Sobol results you want to plot, this example uses the MWD higher import 
# range of 500,000 to 700,000 acre-feet/year that correspond to figure 7c
# os.chdir("../MLP_generated_shortages/mwd_higher/") # change directory to MLP_generated_shortages/mwd_lower for figure 7f

result_S1 = pd.read_csv("param_values_26624_sobol_emulator_mwd_lower.csv_s1.csv", index_col = 0)
result_ST = pd.read_csv("param_values_26624_sobol_emulator_mwd_lower.csv_sT.csv", index_col = 0)

top_3_S1 = pd.DataFrame(columns = ['first', 'second', 'third'], index = result_S1.index)
top_3_ST = pd.DataFrame(columns = ['first', 'second', 'third'], index = result_ST.index)

for i in range(101):
    order = result_S1.iloc[i,:].sort_values(ascending=False).index
    top_3_S1.iloc[i,:] = order[0:3]
    
for i in range(101):
    order = result_ST.iloc[i,:].sort_values(ascending=False).index
    top_3_ST.iloc[i,:] = order[0:3]

#%% 

total_shortage = pd.read_csv("worst_year_total_shortage.csv", index_col = 0)

demand_indoor_artes = pd.read_csv('Artes_V0_indoor_demand_baseline.csv', index_col = 0)
demand_outdoor_artes = pd.read_csv('Artes_V0_outdoor_demand_baseline_adjusted_for_reuse.csv', index_col = 0)
demand_id = total_shortage.columns 

demand_baseline = pd.DataFrame(data = np.zeros((101, 3)), columns = ['indoor','outdoor','total'], index = demand_id)
for i in range(101):
    for j in range(101):
        if demand_id[i] == demand_indoor_artes.ID[j][:-7]:
            demand_baseline.iloc[i,0] = demand_indoor_artes.iloc[j,2:14].sum()

for i in range(101):
    for j in range(97):
        if demand_id[i] == demand_outdoor_artes.ID[j][:-8]:
            demand_baseline.iloc[i,1] = demand_outdoor_artes.iloc[j,2:14].sum()
            
demand_baseline.total = demand_baseline.indoor + demand_baseline.outdoor
demand_baseline.total.sum()
demand_baseline.loc['LAC'] = {'indoor': sum(demand_baseline.indoor), 'outdoor': sum(demand_baseline.outdoor)
                              , 'total': sum(demand_baseline.total)}


#%% Import link data

result_ST = result_ST[result_ST["dummy"] < 0.1]

def source_filt(source):
    links = pd.read_csv("Artes_V0_supply_links_baseline.csv", index_col = 0)

    if source != "MWD":
        source_filt = links[links["Origin_Node"] == source]
        
        ST = result_ST.copy()
        ST[source] = 0
        
        for i in range(len(result_ST.iloc[:,0])):
            if ST.index[i] in source_filt.Root_Node[:].values:
                provider = source_filt[source_filt["Root_Node"] == ST.index[i]]
                provider = provider.reset_index(drop = True)
                ST[source][i] = provider.Capacity[0]
        
    else:
        print("selected source is all MWD imports")
        for i in range(len(links.iloc[:,0])):
            if links.Origin_Node[i+1][0:3] == 'MWD':
                pass
            else:
                links.iloc[i,1:] = np.nan
                
        source_filt = links.dropna(thresh = 5)
        
        ST = result_ST.copy()
        ST[source] = 0
        
        for i in range(len(result_ST.iloc[:,0])):
            v = 0
            if ST.index[i] in source_filt.Root_Node[:].values:
                provider = source_filt[source_filt["Root_Node"] == ST.index[i]]
                provider = provider.reset_index(drop = True)
                for j in range(int(len(provider.iloc[:,0])/2)):
                    v += provider.Capacity[j*2]
                    ST[source][i] = v
                
    return pd.merge(ST, demand_baseline, how = "inner",
                           left_index = True, right_index = True)  

filt_ST = source_filt("MWD") # all but MWD work   
plt.figure()
plt.scatter(filt_ST.MWD/filt_ST.total, filt_ST.imports_met)
plt.xlim([-.1,2])

filt_ST = source_filt("GWB_CEN") # all but MWD work   
plt.figure()
plt.scatter(filt_ST.GWB_CEN/filt_ST.total, filt_ST.gw_cen)
plt.xlim([-.1,2])

import matplotlib.pyplot as plt

filt_ST = source_filt("MWD") # all but MWD work   
MWD_supplied = filt_ST[filt_ST["MWD"] > 0]
MWD_not_supplied = filt_ST[filt_ST["MWD"] == 0]

filt_ST = source_filt("SUR_OWN") # all but MWD work   
LAA_supplied = filt_ST[filt_ST["SUR_OWN"] > 0]
LAA_not_supplied = filt_ST[filt_ST["SUR_OWN"] == 0]

filt_ST = source_filt("GWB_CEN") # all but MWD work   
GW_CEN_supplied = filt_ST[filt_ST["GWB_CEN"] > 0]
GW_CEN_not_supplied = filt_ST[filt_ST["GWB_CEN"] == 0]

filt_ST = source_filt("GWB_MSG") # all but MWD work   
GW_MSG_supplied = filt_ST[filt_ST["GWB_MSG"] > 0]
GW_MSG_not_supplied = filt_ST[filt_ST["GWB_MSG"] == 0]

data = {
    "MWD_s": MWD_supplied.imports_met/MWD_supplied.iloc[:,0:12].sum(axis = 1),
    "MWD_ns": MWD_not_supplied.imports_met/MWD_not_supplied.iloc[:,0:12].sum(axis = 1), 
    "LAA_s": LAA_supplied.imports_laa/LAA_supplied.iloc[:,0:12].sum(axis = 1), 
    "LAA_ns": LAA_not_supplied.imports_laa/LAA_not_supplied.iloc[:,0:12].sum(axis = 1),
    "GW_CEN_s": GW_CEN_supplied.gw_cen/GW_CEN_supplied.iloc[:,0:12].sum(axis = 1),
    "GW_CEN_ns": GW_CEN_not_supplied.gw_cen/GW_CEN_not_supplied.iloc[:,0:12].sum(axis = 1),
    "GW_MSG_s": GW_MSG_supplied.gw_sgb/GW_MSG_supplied.iloc[:,0:12].sum(axis = 1),
    "GW_MSG_ns": GW_MSG_not_supplied.gw_sgb/ GW_MSG_not_supplied.iloc[:,0:12].sum(axis = 1)
}

data = {
    "MWD_s": MWD_supplied.imports_met,
    "MWD_ns": MWD_not_supplied.imports_met, 
    "LAA_s": LAA_supplied.imports_laa, 
    "LAA_ns": LAA_not_supplied.imports_laa,
    "GW_CEN_s": GW_CEN_supplied.gw_cen,
    "GW_CEN_ns": GW_CEN_not_supplied.gw_cen,
    "GW_MSG_s": GW_MSG_supplied.gw_sgb,
    "GW_MSG_ns": GW_MSG_not_supplied.gw_sgb
}

labels = list(data.keys())
values = list(data.values())      # list of arrays/lists
colors = ["Purple", "Purple", "violet", "violet", 
          "Blue", "Blue", "Cyan", "Cyan",] #, "#2ca02c"]  # one color per category


fig, ax = plt.subplots(figsize=(8, 6))

bp = ax.boxplot(
    values,
    labels=labels,
    patch_artist=True
)

# Apply custom colors per box
for box, color in zip(bp["boxes"], colors):
    box.set(facecolor=color, edgecolor="black", linewidth=1.5, alpha=0.8)

# Style medians, whiskers, etc.
for median in bp["medians"]:
    median.set(color="black", linewidth=2)

#ax.set_title("Boxplot ST for providers categorized by source supply")
ax.set_ylabel("ST", fontsize=16)
ax.set_xlabel("s = supplied by source, ns = not supplied by source", fontsize=16)

# Rotate x‑axis labels by 45°
plt.xticks(rotation=45, ha="right")   # ha="right" keeps text aligned nicel
ax.tick_params(axis='both', which='major', labelsize=16)

plt.tight_layout()
plt.show()

