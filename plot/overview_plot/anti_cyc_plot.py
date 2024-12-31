import xarray as xr
import matplotlib.pyplot as plt
import matplotlib.dates as mdates
import pandas as pd
import cartopy.crs as ccrs
import cartopy.feature as cfeature

# Open the NetCDF file
file_path = '../../data/plot_data/overview_data/anti_cyc_filtered_data.nc'
dataset = xr.open_dataset(file_path)

lat = dataset['latitude'].values
lon = dataset['longitude'].values
time_values = dataset['time'].values

# Convert longitudes from 0-360 to -180 to 180
lon = (lon + 180) % 360 - 180

# Convert datetime64 to pandas datetime, then to Python's datetime
time_python = pd.to_datetime(time_values).to_pydatetime()

# Convert these to Matplotlib date numbers
numeric_time = mdates.date2num(time_python)

# Define a square aspect plot
fig, ax = plt.subplots(figsize=(10, 10), subplot_kw={'projection': ccrs.PlateCarree()})

# Scatter plot for lat/lon with colored time
scatter = ax.scatter(lon, lat, c=numeric_time, cmap='viridis', s=10, alpha=0.7, label='Eddy Tracks')

# Load station data
stations_df = pd.read_csv('../../data/plot_data/stations_data/stations.csv', sep=',')  # Assuming comma-separated
station_lat = stations_df['lat'].values
station_lon = stations_df['long'].values

# Plot each station as a dot
ax.scatter(station_lon, station_lat, color='black', s=45, marker='x', label='Stations')

# Add coastlines and limit the extent to the data range
ax.set_extent([lon.min(), lon.max(), lat.min(), lat.max()], crs=ccrs.PlateCarree())

land = cfeature.NaturalEarthFeature('physical', 'land', '50m', edgecolor='darkgrey', facecolor='grey')
ax.add_feature(land, zorder=0)

# Add titles
plt.title('Anti-Cyclonic Eddy Tracks and Stations Over Time')

# Add gridlines
gl = ax.gridlines(draw_labels=True, linewidth=0.5, color='gray', alpha=0.5, linestyle='--')
gl.top_labels = False 
gl.right_labels = False

# Set formatters to display latitude as simple numbers without degrees symbol
gl.xlabel_style = {'size': 10}
gl.ylabel_style = {'size': 10}
gl.xformatter = plt.FuncFormatter(lambda val, pos: f'{val:.1f}')
gl.yformatter = plt.FuncFormatter(lambda val, pos: f'{val:.1f}')

# Manually add axis labels
# Manually add axis labels closer to the plot
fig.text(0.5, 0.02, 'Longitude', ha='center', fontsize=12)
fig.text(0.08, 0.5, 'Latitude', va='center', rotation='vertical', fontsize=12)

cb = plt.colorbar(scatter, ax=ax, orientation='vertical', pad=0.01, fraction=0.02, aspect=18)
cb.set_label('Time')

# Format date on colorbar
cb.ax.yaxis.set_major_formatter(mdates.DateFormatter('%Y-%m-%d'))

# Add legend
plt.legend()

plt.show()
