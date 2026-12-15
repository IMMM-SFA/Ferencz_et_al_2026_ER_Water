# -*- coding: utf-8 -*-

import os 
import matplotlib.pyplot as plt
import matplotlib.ticker as mtick
import numpy as np
import pandas as pd 
import statsmodels.api as sm

# Path to Training Data 
training_data_path = "C:/Users/fere556/OneDrive - PNNL/Documents/Artes/Artes_paper/LA_Sensitivity_Analysis_Repo/output_sobol_13312/" # add absolute path to Artes model outputs of water shortage, generated in Step 2 and processed in Step 3
shortage_results = pd.read_csv(training_data_path + "worst_year_total_shortage_full_ensemblescenario.csv", index_col = 0) # these outputs are from Step 3
input_features = pd.read_csv(training_data_path + "param_values_13312_sobol_HPC.csv", index_col = 0)  # these are in Step 1

for i in range(len(shortage_results.iloc[:,0])):
    if sum(shortage_results.iloc[i,:].values) == 0:
        shortage_results.iloc[i,:] = np.nan
        input_features.iloc[i,:] = np.nan
        
shortage_results = shortage_results.dropna()
input_features = input_features.dropna()

# Calculate total regional shortage 
shortage_results['LAC'] = shortage_results.sum(axis = 1) # total regional shortage = sum of individual shortage columns

# Aggregate shortage to mwd regions: shortage aggregated to MWD wholesale regions
path = "C:/Users/fere556/OneDrive - PNNL/Documents/Artes/Artes_paper/LA_Sensitivity_Analysis_Repo/GitHub/Workflow/Step_4_MLP_predictor/Inputs/" # "./Inputs/" # add absolute path to Provider_MWD_groupings.csv
provider_groups_labels = pd.read_csv(path + "Provider_MWD_groupings.csv")

shortage_results_T = shortage_results.copy()
shortage_T = shortage_results_T.transpose()
shortage_T =  pd.merge(shortage_T , provider_groups_labels, left_index=True,
                                right_on = 'Demand_node', how = 'inner')

shortage_T_groups = shortage_T.groupby(['MWD_region']).sum()
shortage_mwd_groups = shortage_T_groups.transpose()

# Append mwd wholesale region shortage columns to provider results 
shortage_results = pd.concat([shortage_results, shortage_mwd_groups], axis=1)

# Compute LOWESS curve for total LAC shortage, user could generate this same figure ONLY for a specific provider or for MWD wholesale regions
lowess = sm.nonparametric.lowess
trend = lowess(shortage_results.LAC, input_features.imports_met*700000, frac=0.3)  # frac controls smoothing window


plt.figure(dpi = 300)
plt.scatter(input_features.imports_met*700000, shortage_results.LAC, alpha = 0.15, marker = '.', label = 'simulated scenario')
plt.plot(trend[:, 0], trend[:, 1], color='red', linewidth=2, label='LOWESS Fit')
plt.gca().yaxis.set_major_formatter(mtick.StrMethodFormatter('{x:,.0f}'))
plt.gca().xaxis.set_major_formatter(mtick.StrMethodFormatter('{x:,.0f}'))
plt.xticks(rotation=90)
plt.ylabel("Total regional worst year shortage (ac-ft)")
plt.xlabel("MWD annual import level (ac-ft)")
plt.legend()
plt.tight_layout()