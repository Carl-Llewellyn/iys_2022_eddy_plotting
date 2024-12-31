# IYS 2022 Data Extraction and Plotting

Data extraction and plotting Python files for "Spatiotemporal patterns of salmon habitat usage in the North East Pacific over the winter uncovered by environmental DNA".

## Original Unfiltered Data 

This repository does not host the .nc data due to licensing restrictions. However, the data can be found here: https://www.aviso.altimetry.fr/en/data/products/value-added-products/global-mesoscale-eddy-trajectory-product.html.

Place both of the .nc files in: "data/original_data" with the names:

```
eddy_trajectory_anticyclonic.nc
eddy_trajectory_cyclonic.nc
```

## Filtered Data and Scripts

The scripts under "extraction/" will extract data from the unfiltered .nc files with the following parameters for the detail extraction data:

```
lat_bounds = (40, 55)
lon_bounds = (215, 230)  # For 0-360 system representing -180 to -80
time_start = '2022-02-21'
time_end = '2022-03-22'
```

In addition, the overview extraction data:

```
lat_bounds = (40, 60)
lon_bounds = (180, 240)  # For 0-360 system representing -180 to -80
time_start = '2021-09-30'
time_end = '2022-03-30'
```

This will output data to "data/plot_data/"


## Plotting scripts

Scripts are under "plot/". There are two plots in the "overview_plot/" directory, which are anticyclonic and cyclonic eddies that show an overview of the entire study area. There is one plot under the "detail_plot/" that shows a close-up of the southeast of the study area.
