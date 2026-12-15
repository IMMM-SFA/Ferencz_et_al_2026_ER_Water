import os 
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from scipy.interpolate import griddata

os.chdir("C:/Users/fere556/OneDrive - PNNL/Documents/Artes/Artes_paper/LA_Sensitivity_Analysis_Repo/GitHub/Figures/Figures_9_and_10/Figure_9_and_10_files") 

# simulated scenario ensemble results 
total_shortage = pd.read_csv("worst_year_total_shortage.csv", index_col = 0)
#outdoor_shortage = pd.read_csv("worst_year_outdoor_shortage.csv", index_col = 0)
#indoor_shortage = pd.read_csv("worst_year_indoor_shortage.csv", index_col = 0)

scenarios = pd.read_csv("param_values_13312_sobol_HPC.csv", index_col = 0)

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

total_shortage['LAC'] = total_shortage.sum(axis = 1) # Calculate total regional shortage 

#%% Calculate demand and shortage for MWD groupings 

provider_groups_labels = pd.read_csv("Provider_MWD_groupings.csv")

# Calculate total demand based on MWD groupings and LAC 
demand_baseline_mwd = pd.merge(demand_baseline , provider_groups_labels, left_index=True,
                                right_on = 'Demand_node', how = 'inner')

demand_baseline_mwd = demand_baseline_mwd.groupby(['MWD_region']).sum()
demand_baseline = pd.concat([demand_baseline, demand_baseline_mwd], axis=0)

# Calculate total shortage for MWD groupings and LAC
# Aggregate shortage to mwd regions 
shortage_results_T = total_shortage.copy()
shortage_T = shortage_results_T.transpose()
shortage_T =  pd.merge(shortage_T , provider_groups_labels, left_index=True,
                                right_on = 'Demand_node', how = 'inner')

shortage_T_groups = shortage_T.groupby(['MWD_region']).sum()
shortage_mwd_groups = shortage_T_groups.transpose()

# Append mwd columns to provider results 
shortage_results = pd.concat([total_shortage, shortage_mwd_groups], axis=1)

#%% Figure 9 Shortage frequency plots for MWD import ranges 

# First step, Quality Control Check param distributions for MWD ranges 
mwd_lower = [0.428, 0.57, 0.71]# multiplier bounds on MWD imports for 300, 400, 500 kacft
mwd_upper = [0.57, 0.71, 0.857]# multiplier bounds on MWD imports for 400, 500, 600 kacft
row = [0,0,0,0,1,1,1,1,2,2,2,2]
col = [0,1,2,3,0,1,2,3,0,1,2,3]
params = scenarios.columns[1:]
colors = ['r','b','g']
fig, axes = plt.subplots(3,4, figsize = (12,8))
for i in range(len(mwd_lower)):
    # Filter shortage results based on Supply criteria
    # MWD import range 
    filtered_df = scenarios[(scenarios['imports_met'] >= mwd_lower[i]) & (scenarios['imports_met'] <= mwd_upper[i])]

    # Plot distributions of scenario param values 
    for j in range(11):
        values = filtered_df[params[j]].values
        bin_edges = np.array([0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9, 1.0])
        
        counts, edges = np.histogram(values, bins=bin_edges)
        
        widths = edges[1:] - edges[:-1]
        centers = (edges[:-1] + edges[1:]) / 2
        
        axes[row[j], col[j]].bar(edges[:-1], counts, width=widths, align='edge', edgecolor= colors[i], alpha=0.7)
        
        if i == 2:
            axes[row[j], col[j]].set_title(params[j])
            
axes[2,3].set_visible(False)
axes[0,0].set_ylabel('Count')
axes[1,0].set_ylabel('Count')
axes[2,0].set_ylabel('Count')
axes[2,0].set_xlabel('Value')
axes[2,1].set_xlabel('Value')
axes[2,2].set_xlabel('Value')
axes[1,3].set_xlabel('Value')
fig.suptitle('Parameter distributions for MWD import ranges', fontsize=16)
plt.grid(True, alpha=0.3)
plt.tight_layout()

         
# Create Dataframes to store shortage frequency metrics 
shortage_dist_df = []
for scenario in ['MWD_increment_1' , 'MWD_increment_2', 'MWD_increment_3']:
    
    df = pd.DataFrame(data = np.zeros((len(demand_baseline.index),4)), index = demand_baseline.index, 
                          columns = ['scenario','10_perc', '20_perc','30_perc'])
    df['scenario'] = scenario
    shortage_dist_df.append(df)

# Step 1 convert to shortage ratio
check = []
for i in range(108):
     check.append(shortage_results.columns[i] == demand_baseline.index[i])
sum(check)

shortage_ratio = shortage_results.divide(demand_baseline.total, axis = 1) 

# Step 2 concatenate Scenario and Total_Shortage DataFrames 
joined_df = pd.concat([scenarios, shortage_ratio], axis = 1)

# Step 3 filter shortage results based on Supply criteria
# MWD import range 
shortage_thresh = [0.1, 0.2, 0.3]
for i in range(len(mwd_lower)): # each MWD import scenario
    filtered_df = joined_df.copy() 
    filtered_df = filtered_df[(scenarios['imports_met'] >= mwd_lower[i]) & (scenarios['imports_met'] <= mwd_upper[i])]
    #filtered_df = filtered_df[(scenarios['gw_cen'] > 0.8)]
    
    # Step 4 for each column (provider ID or group ID) calculate binary shortage outcome
    # accross multiple shortage % criteria (10%, 20%, 30%)
    
    for j in range(108): # each provider or grouping 
        data = filtered_df.copy()
        data = data[demand_baseline.index[j]]
        
        for k in range(len(shortage_thresh)): # each shortage threshold 
            data_provider = data.copy()
            data_provider  = data_provider[data_provider  >= shortage_thresh[k]]
            shortage_dist_df[i].iloc[j,k+1] = len(data_provider)/len(data)


# Option to drop certain rows (providers) from shortage_dist_df before plotting 
drop = ['INF_CSB', 'IRR_KIN', 'CTY_IND', 'IRR_SMT','MWD']
for i in range(len(mwd_upper)):
    for k in range(len(drop)):
        shortage_dist_df[i] = shortage_dist_df[i].drop(drop[k])

#fig, axes = plt.subplots(3, 2, figsize = (8,5))
fig, axes = plt.subplots(
    nrows=3, ncols=2,
    figsize=(8, 8),
    constrained_layout=True,                 # better spacing than tight_layout
    sharey=False,                             # share y across columns (optional)
    gridspec_kw={'width_ratios': [3, 1]}     # 2:1 column width ratio
)

colors = ["#0072B2","#009E73", "#E69F00"]

for i in range(len(mwd_lower)):
    for j in range(len(shortage_thresh)):
        # Example: your 1D array
        data = shortage_dist_df[i].iloc[:-6,j+1] 
        
        # Sort data
        x = np.sort(data)
        
        # Compute empirical CDF values
        n = x.size
        y = np.arange(1, n + 1) / n  # ranks / n gives proportion <= x
        
        # Plot as a step function (common for ECDFs)
        #plt.figure(figsize=(6,4))
        axes[i,0].step(y, x, color = colors[j]) #where='post', label='Empirical CDF')
        axes[i,1].scatter(np.arange(6), shortage_dist_df[i].iloc[97:,j+1], edgecolors = colors[j], facecolors='none')
        # plt.xlabel('Value')
        # plt.ylabel('CDF (P[X ≤ x])')
        # plt.grid(True, alpha=0.3)
        # plt.legend()
        # plt.show()
        
axes[1,0].set_ylabel('Fraction of scenarios exceeding threshold')
axes[2,0].set_xlabel('Fraction of providers')
axes[0,1].set_xticks([0, 1, 2, 3, 4, 5])
axes[1,1].set_xticks([0, 1, 2, 3, 4, 5])
axes[2,1].set_xticks([0, 1, 2, 3, 4, 5])
axes[0,1].set_xticklabels([])
axes[1,1].set_xticklabels([])
axes[2,1].set_xticklabels(shortage_dist_df[i].iloc[97:,0].index, rotation=90)
for ax in fig.axes:
    ax.set_ylim(0, 0.95)

plt.tight_layout()

#%% Map outdoor shortage for selected scenario (row of scenarios dataframe)
# For figure 9, map fraction of scenarios with >20% shortage "20_perc" is the column name, map could 
# be made for 10% or 30% shortage thresholds as well

import geopandas

shortage = shortage_dist_df[0] # use indexes 0, 1, 2 to select the three MWD import intervals


service_bnds = geopandas.read_file("Artes_service_regions_updated.shp")  
service_bnds = service_bnds.to_crs(epsg=3857) # convert CRS to basemap CRS 

service_bnds = service_bnds.where(service_bnds.Artes_se_3 == 1)
service_bnds = service_bnds.dropna(thresh = 3)
service_bnds = service_bnds.reset_index(drop = True)

for i in range(92):
    if service_bnds.Artes_serv[i][0:7] == 'IOU_PWC':
        service_bnds.Artes_serv[i] = 'IOU_PWC'
    elif service_bnds.Artes_serv[i][0:11] == 'IOU_SWS_WLM':
        service_bnds.Artes_serv[i] = 'IOU_SWS_WLM'
    else:
        continue
    
provider_shortage = pd.merge(service_bnds, shortage, left_on='Artes_serv', 
                            right_index = True, how='inner')    

ax = provider_shortage.plot(column = '20_perc', vmin = 0, vmax = 1, cmap = 'magma_r', edgecolor = None, legend = True)
ax.set_axis_off()

#%% Figure 10 Shortage frequency plots - testing effect of gw basins (main san gabriel and central)
#                              and initial reservoir storage

# Create Dataframes to store shortage frequency metrics 
shortage_dist_df = []
for scenario in ['MWD_increment_1' , 'MWD_increment_2']:
    
    df = pd.DataFrame(data = np.zeros((len(demand_baseline.index),7)), index = demand_baseline.index, 
                          columns = ['scenario','GW_SGB', 'GW_CEN','Initial_Storage', 'GW_only','All', 'baseline'])
    df['scenario'] = scenario
    shortage_dist_df.append(df)

# filter shortage results based on Supply criteria
# MWD import range 
mwd_lower = [0.428, 0.57] # MWD annual lower bounds 300 and 400 kacft
mwd_upper = [0.57, 0.71] # MWD annual upper bounds 400 and 500 kacft 
shortage_thresh = [0.2]
for i in range(len(mwd_lower)): # each MWD import scenario
    filtered_df = joined_df.copy() 
    
    filtered_df = filtered_df[(scenarios['imports_met'] >= mwd_lower[i]) & (scenarios['imports_met'] <= mwd_upper[i])]
     
    for k in range(6): # each supply scenario, fixed shortage ratio threshold
        supply_df = filtered_df.copy()
    
        if k == 0:
            supply_df = supply_df[(scenarios['gw_sgb'] > 0.75)]
        if k == 1:
            supply_df = supply_df[(scenarios['gw_cen'] > 0.75)]
        if k ==2:
            supply_df = supply_df[(scenarios['initial_storage'] > 0.5)]
        if k == 3:
            supply_df = supply_df[(scenarios['gw_sgb'] > 0.75) & (scenarios['gw_cen'] > 0.75)]
        if k == 4:
            supply_df = supply_df[(scenarios['initial_storage'] > 0.5) & (scenarios['gw_sgb'] > 0.75) & (scenarios['gw_cen'] > 0.75)]
        if k == 5:
            pass
        
        for j in range(108): # each provider or grouping 
            data = supply_df.copy()
            data = data[demand_baseline.index[j]]
            
            # each column (provider ID or group ID) calculate binary shortage outcome
            data_provider = data.copy()
            data_provider  = data_provider[data_provider  >= shortage_thresh[0]]
            shortage_dist_df[i].iloc[j,k+1] = len(data_provider)/len(data)


# Option to drop certain rows (providers) from shortage_dist_df before plotting 
drop = ['INF_CSB', 'IRR_KIN', 'CTY_IND', 'IRR_SMT','MWD']
for i in range(len(mwd_upper)):
    for k in range(len(drop)):
        shortage_dist_df[i] = shortage_dist_df[i].drop(drop[k])

#fig, axes = plt.subplots(3, 2, figsize = (8,5))
fig, axes = plt.subplots(
    nrows=2, ncols=2,
    figsize=(8, 8),
    constrained_layout=True,                 # better spacing than tight_layout
    sharey=False,                             # share y across columns (optional)
    gridspec_kw={'width_ratios': [3, 1]}     # 2:1 column width ratio
)

colors = ["#0072B2","#009E73", "#E69F00", "b", "k", 'r']

for i in range(len(mwd_lower)):
    for j in range(6):
        # Example: your 1D array
        data = shortage_dist_df[i].iloc[:-6,j+1] 
        
        # Sort data
        x = np.sort(data)
        
        # Compute empirical CDF values
        n = x.size
        y = np.arange(1, n + 1) / n  # ranks / n gives proportion <= x
        
        # Plot as a step function (common for ECDFs)
        #plt.figure(figsize=(6,4))
        axes[i,0].step(y, x, color = colors[j]) #where='post', label='Empirical CDF')
        axes[i,1].scatter(np.arange(6), shortage_dist_df[i].iloc[97:,j+1], edgecolors = colors[j], facecolors='none')
        # plt.xlabel('Value')
        # plt.ylabel('CDF (P[X ≤ x])')
        # plt.grid(True, alpha=0.3)
        # plt.legend()
        # plt.show()
        
axes[0,0].set_ylabel('Fraction of scenarios exceeding threshold')
axes[1,0].set_xlabel('Fraction of providers')
axes[0,1].set_xticks([0, 1, 2, 3, 4, 5])
axes[1,1].set_xticks([0, 1, 2, 3, 4, 5])
#axes[2,1].set_xticks([0, 1, 2, 3, 4, 5])
axes[0,1].set_xticklabels([])
axes[1,1].set_xticklabels([])
axes[1,1].set_xticklabels(shortage_dist_df[i].iloc[97:,0].index, rotation=90)
# for ax in fig.axes:
#     ax.set_ylim(0, 0.4)

plt.tight_layout()


