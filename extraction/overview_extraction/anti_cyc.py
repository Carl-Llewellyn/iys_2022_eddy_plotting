import xarray as xr
import pandas as pd
from dask.diagnostics import ProgressBar

def filter_eddy_data(file_path, output_path, lat_bounds, lon_bounds, time_start, time_end):
    # Load the dataset
    ds = xr.open_dataset(file_path, chunks={'obs': 1000000})  # Adjust chunk size as needed

    # Convert the time strings to pandas datetime objects
    time_start = pd.to_datetime(time_start)
    time_end = pd.to_datetime(time_end)

    # Create boolean masks for latitude and longitude
    lat_mask = (ds.latitude >= lat_bounds[0]) & (ds.latitude <= lat_bounds[1])

    # Longitude mask for 0-360 representation
    lon_mask = (ds.longitude >= lon_bounds[0]) & (ds.longitude <= lon_bounds[1])

    # Compute the combined mask
    combined_mask = (lat_mask & lon_mask).compute()

    # Apply the combined mask to filter the dataset
    filtered_ds = ds.where(combined_mask, drop=True)

    # Now filter based on time range
    time_mask = (filtered_ds.time >= time_start) & (filtered_ds.time <= time_end)
    time_mask = time_mask.compute()  # Ensure the time mask is computed

    filtered_ds = filtered_ds.where(time_mask, drop=True)

    # Save the filtered data to a new NetCDF file
    with ProgressBar():
        filtered_ds.to_netcdf(output_path)

    # Close datasets
    ds.close()
    filtered_ds.close()

# Define your filtering criteria for 0-360 longitude
lat_bounds = (40, 60)
lon_bounds = (180, 240)  # For 0-360 system representing -180 to -80
time_start = '2021-09-30'
time_end = '2022-03-30'

# File paths
file_path = "../../data/original_data/eddy_trajectory_anticyclonic.nc"
output_path = '../../data/plot_data/detail_data/filtered/anti_cyc_filtered_data.nc'

# Execute the filtering
filter_eddy_data(file_path, output_path, lat_bounds, lon_bounds, time_start, time_end)
