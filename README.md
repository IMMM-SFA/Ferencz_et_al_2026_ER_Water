# Ferencz-et_al_2026_ER_Water

**Global sensitivity analysis of factors controlling urban water security in Los Angeles County under severe drought**

Stephen B. Ferencz<sup>1\*</sup>, Chris R. Vernon Last<sup>1</sup>,  Erik Porse<sup>2</sup>, Patrick M. Reed <sup>3</sup>, and Jim Yoon<sup>1, 

<sup>1 </sup>Pacific Northwest National Laboratory, Richland, WA, USA.

<sup>2 </sup> California Institute for Water Resources, University of California Agriculture and Natural Resources, Davis, CA 

<sup>2 </sup> School of Civil and Environmental Engineering, Cornell University, Ithica, NY 

\* corresponding author:  stephen.ferencz@pnnl.gov

## Abstract
Uncertainties in future water supply and demand pose major challenges for urban water systems’ ability to understand and manage risk. In regions with shared supply sources, hierarchical governance, or diverse supply portfolios, these uncertainties compound, making it difficult to characterize vulnerabilities and identify underlying drivers of water shortage. With multiple shared supply sources and a highly fragmented physical and institutional supply system, Los Angeles County (LAC) exemplifies these challenges. We adapt the Artes regional water supply optimization model for LAC to perform a variance‐based Sobol global sensitivity analysis. We quantify how 11 uncertain supply and demand parameters influence water shortages across more than 90 water providers during severe three‐year drought stress test scenarios. Results show that Metropolitan Water District (MWD) imports are the most dominant single factor, even for many providers without a direct MWD connection. Groundwater yields and antecedent reservoir storage also have broad regional influence, while near-term efforts related to documented reuse projects and residential efficiency targets are less influential. High total‐order Sobol indices reveal that parameter interactions, rather than single factors, drive system‐level vulnerability. We find that modeled parameter importance is spatially heterogeneous and shifts across MWD-import regimes, indicating that regional shortage vulnerability, while heavily influenced by MWD imports, remains strongly dependent on the other supply and demand factors. This analysis offers insights transferable to regional water networks with similar structural characteristics, such as shared resource pools, fragmented utility governance, and hierarchical allocation rules.

## Journal reference
Ferencz, S. B., Vernon, C. R., Porse, E., Reed, P. M., & Yoon, J. (2026). Global sensitivity analysis of factors controlling urban water security in Los Angeles County under severe drought. Environmental Research: Water, 2(4), 045010.

## Code reference
NA  

## Data reference

### Input data
- This work adapts the [Artes](https://github.com/erikporse/artes) optimization model -- a network flow based optimization model designed for Gurobi -- using Pyomo and IPOPT. Our model relies on much of the underlying model structure and water system attribute inputs (topology of water system connections and their link capacities) used by Artes. Detailed description of the model we use for this experiment is provided in the Supplement to the paper. 
- Water service provider monthly [water supply data](https://www.waterboards.ca.gov/water_issues/programs/conservation_portal/conservation_reporting.html). Used to update monthly demands for service regions. Supply data for 2017-2021 is used to derive average monthly demands for water providers. Indoor and outdoor components were informed by the baseline outdoor demand from [Ferencz et al. 2025](https://data.msdlive.org/records/s581n-tye84). 
- Topology for added service providers sourced from [Urban Water Management Plans](https://wuedata.water.ca.gov/uwmp_plans.asp?cmd=2020). 
- Geospatial data for water service boundaries. [California Drinking Water System Area Boundary Layer (SABL)](https://www.arcgis.com/home/item.html?id=b2b64ea93a954b7caab0f0999f47e019). 

### Output data
All simulation outputs and data necessary to reproduce our results are available at:
Ferencz, S., Yoon, J., & Vernon, C. (2026). Sensitivity Analysis of Drivers Water Shortage in the Los Angeles Region During Drought (Version v1) [Data set]. MSD-LIVE Data Repository. https://doi.org/10.57931/3363338

## Contributing modeling software
| Model | Version | Repository Link | Usage |
|-------|---------|-----------------|-------|
| IPOPT   | 3.11.1  | https://github.com/coin-or/Ipopt | optimization solver | 
| Pyomo   | 6.4.4 | https://www.pyomo.org/ | optimization programming |
| SALIb   | 1.4.7 | https://github.com/SALib/SALib | Sobol sensitivity sampling and analysis |
| scikit-learn | 1.0.2 | https://scikit-learn.org | multilayer perceptron shortage emulator |
| GeoPandas | 0.9.0 | https://geopandas.org/ | geospatial visualization |

## Reproduce my experiment

1. Install the software components required to conduct the experiment from [contributing modeling software](#contributing-modeling-software)
2. The entire experiment workflow is documented in the Workflow directory. Each step builds on the outputs from the previous step. ReadMe files in each subdirectory of Workflow describe the inputs and outputs of each step.
3. Code for analysis and visualization is provided the Figures directory. Large file size outputs used for analysis are stored in the associated [MSDLive repository](https://doi.org/10.57931/3363338) and need to be downloaded for analysis. 

| Workflow Step | Description | 
| --- | --- | 
| Step_1_generate_Sobol_samples | Generate scenario sample datasets used for the Sobol sensitivity analysis 
| Step_2_simulate_ensemble_of_drought_scenarios | Model code and code to run model in parallel on HPC
| Step_3_process_simulation_outputs | Aggregates model results from individual ouputs into master output files
| Step_4_MLP_shortage_emulator | Train MLP feed forward nueral network on simulated output data to predict worst year (or total 3-year) shortage given scenario parameter settings generated in Step 1

## Reproduce my figures
Use the scripts found in the `figures` directory to reproduce the figures used in this publication.

| Figure Number(s) | Script Name | Description |
| --- | --- | --- |
| 1 | no script, figure made in inkscape | map of study region and overview of water supply sources  
| 2 | `Figure_2_Mapping_supply_sources_and_demands.py` | generates maps expressing supply source capacity as fraction of recent water demand 
| 3 | `Figure_3_Artes_topology_plots.py` | generates maps of node-link topology for different supply connection types
| 4 | `Figure_4_MLP_performance_metrics.py` | boxplots of MLP emulator performance on the testing data (~2,600 scenarios) and plots 4 examples of simulated vs. emulated shortage
| 5 | `Figure_5_shortage_maps.py` | maps of water provider shortage fractions under four example scenarios 
| 6 | `Figure_6.py` | plot of total worst year regional shortage vs annual MWD imports with LOWESS curve
| 7, 8 | `Figures_7_and_8.py` | maps of ranked ST (and optionally S1) results and distributions of ST (and optionally S1) results 
| 9, 10 | `Figure_9_and_10.py` | shortage frequency results for providers and wholesale regions under different thresholds of MWD import, Groundwater, and Intial Reservoir Storage ranges

