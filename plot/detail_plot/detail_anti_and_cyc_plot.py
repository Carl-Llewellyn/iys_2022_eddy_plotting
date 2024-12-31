import xarray as xr
import matplotlib.pyplot as plt
import pandas as pd
import cartopy.crs as ccrs
import cartopy.feature as cfeature
from matplotlib.patches import Circle
import math
from matplotlib.lines import Line2D
from matplotlib.cm import ScalarMappable
from matplotlib.colors import Normalize
from matplotlib.colors import LinearSegmentedColormap
import numpy as np

station_size = 450
labels_size = 26
# Load Cyclonic Data
cyc_file_path = '../../data/plot_data/detail_data/filtered/cyc_filtered_data.nc'
cyc_dataset = xr.open_dataset(cyc_file_path)
cyc_lat = cyc_dataset['latitude'].values
cyc_lon = cyc_dataset['longitude'].values
cyc_radius = cyc_dataset['effective_radius'].values
cyc_time_values = cyc_dataset['time'].values

# Convert longitudes from 0-360 to -180 to 180
cyc_lon = (cyc_lon + 180) % 360 - 180

# Convert time to day-of-year
cyc_doy = pd.to_datetime(cyc_time_values).dayofyear

# Load Non-Cyclonic Data
non_cyc_file_path = '../../data/plot_data/detail_data/filtered/anti_cyc_filtered_data.nc'
non_cyc_dataset = xr.open_dataset(non_cyc_file_path)
non_cyc_lat = non_cyc_dataset['latitude'].values
non_cyc_lon = non_cyc_dataset['longitude'].values
non_cyc_radius = non_cyc_dataset['effective_radius'].values 
non_cyc_time_values = non_cyc_dataset['time'].values

# Convert longitudes from 0-360 to -180 to 180
#non_cyc_lon = (non_cyc_lon + 180) % 360 - 180

# Convert time to day-of-year
non_cyc_doy = pd.to_datetime(non_cyc_time_values).dayofyear

# Load Station Data
stations_df = pd.read_csv('../../data/plot_data/stations_data/stations.csv')
station_lat = stations_df['lat'].values
station_lon = stations_df['long'].values
station_doy = stations_df['day_of_year'].values

# --- Group Stations with a Threshold of 0.1 Degrees ---
# Round latitude and longitude to one decimal place to create groups
stations_df['lat_rounded'] = stations_df['lat'].round(1)
stations_df['long_rounded'] = stations_df['long'].round(1)

# Group by the rounded latitude and longitude
station_counts = stations_df.groupby(['lat_rounded', 'long_rounded']).size().reset_index(name='counts')

unique_station_lat = station_counts['lat_rounded'].values
unique_station_lon = station_counts['long_rounded'].values
unique_station_counts = station_counts['counts'].values

# --- Debug: Print Maximum Station Count ---
max_count = unique_station_counts.max()
print(f"Debug: Maximum number of occurrences for any station: {max_count}")

# Optional: Print all station counts for detailed debugging
# print("Debug: All unique stations with their counts:")
# print(station_counts)

# Define a list of markers corresponding to the counts
# Index 0: count=1, Index 1: count=2, etc.
markers = ['x', 'o', 's', 'D', '^', 'v', '<', '>', 'p', '*']

# Function to get marker based on count
def get_marker(count):
    if count <= len(markers):
        return markers[count - 1]
    else:
        # If count exceeds the predefined markers, use the last marker
        return markers[-1]

# Define Color Maps
cyccmap = LinearSegmentedColormap.from_list(
    "cyc", ["#003f5c", "#375a7f", "#4a91c4", "#70b9e8", "#c9eafc"]
)
noncyccmap = LinearSegmentedColormap.from_list(
    "noncyc", ["#ffdd00", "#ffaa00", "#ff7700", "#d62828", "#780000"]
)

# Define Overall DOY Range for Normalization
min_doy = 52
max_doy = 81
norm_cyc = Normalize(vmin=min_doy, vmax=max_doy)
norm_non_cyc = Normalize(vmin=min_doy, vmax=max_doy)

# Function to convert radius in meters to latitude and longitude degree changes
def radius_to_lat_long(radius_meters, latitude_deg):
    # Convert latitude to radians for cosine calculation
    latitude_rad = math.radians(latitude_deg)
    # Calculate latitude degree change (approximation)
    lat_degree_change = radius_meters / 111320  # 1 degree of latitude ≈ 111,320 meters
    # Calculate longitude degree change (using cosine of latitude)
    try:
        lon_degree_change = radius_meters / (111320 * math.cos(latitude_rad))
    except ZeroDivisionError:
        lon_degree_change = 0
    return lat_degree_change, lon_degree_change

# Create a single figure and axis with PlateCarree projection
fig, ax = plt.subplots(figsize=(12, 10), subplot_kw={'projection': ccrs.PlateCarree()})

# Add map features
land = cfeature.NaturalEarthFeature(
    'physical', 'land', '50m',
    edgecolor='darkgrey', facecolor='lightgrey'
)
ax.add_feature(land, zorder=0)
ax.add_feature(cfeature.COASTLINE, linewidth=0.5)
ax.add_feature(cfeature.BORDERS, linewidth=0.5)

# Set extent to the specified lat/lon bounds
lon_min, lon_max, lat_min, lat_max = [-144, -133, 44, 51]
ax.set_extent([lon_min, lon_max, lat_min, lat_max], crs=ccrs.PlateCarree())

# Plot Cyclonic Eddies
for lon, lat, radius, doy in zip(cyc_lon, cyc_lat, cyc_radius, cyc_doy):
    color_cyc = cyccmap(norm_cyc(doy))  # Map day-of-year to color
    lat_change, lon_change = radius_to_lat_long(radius, lat)
    circle = Circle(
        (lon, lat), lat_change, color=color_cyc, alpha=0.7, transform=ccrs.PlateCarree(), zorder=2
    )
    ax.add_patch(circle)

# Plot Anti-Cyclonic Eddies
for lon, lat, radius, doy in zip(non_cyc_lon, non_cyc_lat, non_cyc_radius, non_cyc_doy):
    color_non_cyc = noncyccmap(norm_non_cyc(doy))  # Map day-of-year to color
    lat_change, lon_change = radius_to_lat_long(radius, lat)
    circle = Circle(
        (lon, lat), lat_change, color=color_non_cyc, alpha=0.7, transform=ccrs.PlateCarree(), zorder=2
    )
    ax.add_patch(circle)

# Plot Stations with Different Markers Based on Counts
for lat, lon, count in zip(unique_station_lat, unique_station_lon, unique_station_counts):
    marker = get_marker(count)
    ax.scatter(
        lon, lat, color='black', s=station_size, marker=marker,
        transform=ccrs.PlateCarree(), zorder=3
    )

# Gridlines
gl = ax.gridlines(draw_labels=True, linewidth=0.5, color='gray', alpha=0.5, linestyle='--')
gl.xformatter = plt.FuncFormatter(lambda val, pos: f'{val:.1f}')
gl.yformatter = plt.FuncFormatter(lambda val, pos: f'{val:.1f}')
gl.top_labels = False
gl.right_labels = False
# Set the font size for the grid labels
gl.xlabel_style = {'size': labels_size}  # You can change 18 to your preferred font size
gl.ylabel_style = {'size': labels_size}  # You can change 18 to your preferred font size

# Create ScalarMappers for colorbars
sm_cyc = ScalarMappable(norm=norm_cyc, cmap=cyccmap)
sm_cyc.set_array([])
sm_non_cyc = ScalarMappable(norm=norm_non_cyc, cmap=noncyccmap)
sm_non_cyc.set_array([])

# Add Cyclonic Colorbar
cbar_cyc = fig.colorbar(sm_cyc, ax=ax, orientation='vertical', pad=0.02, fraction=0.046)
cbar_cyc.set_label('Cyclonic DOY', fontsize=labels_size)
cbar_cyc.set_ticks(np.linspace(min_doy, max_doy, num=7))
cbar_cyc.set_ticklabels([str(int(tick)) for tick in np.linspace(min_doy, max_doy, num=7)])
cbar_cyc.ax.tick_params(labelsize=labels_size)  # Adjust '18' to your desired font size

# Add Anti-Cyclonic Colorbar
cbar_non_cyc = fig.colorbar(sm_non_cyc, ax=ax, orientation='vertical', pad=0.08, fraction=0.046)
cbar_non_cyc.set_label('Anti-Cyclonic DOY', fontsize=labels_size)
cbar_non_cyc.set_ticks(np.linspace(min_doy, max_doy, num=7))
cbar_non_cyc.set_ticklabels([str(int(tick)) for tick in np.linspace(min_doy, max_doy, num=7)])
cbar_non_cyc.ax.tick_params(labelsize=labels_size)  # Adjust '18' to your desired font size

# Create Legend Elements for Cyclonic and Anti-Cyclonic Eddies
legend_elements = [
    Line2D([], [], marker='o', color='blue', linestyle='None', markersize=10, alpha=0.7, label='Cyclonic'),
    Line2D([], [], marker='o', color='red', linestyle='None', markersize=10, alpha=0.7, label='Anti-Cyclonic'),
]

# Create Legend Elements for Stations Based on Counts
# To avoid a cluttered legend, we'll limit the number of legend entries to the available markers
for i, marker in enumerate(markers, start=1):
    if i > max_count:
        break
    legend_elements.append(
        Line2D([], [], marker=marker, color='black', linestyle='None', markersize=10, label=f'Station count: {i}')
    )

# Optionally, add a legend entry for counts exceeding the predefined markers
if max_count > len(markers):
    legend_elements.append(
        Line2D([], [], marker=markers[-1], color='black', linestyle='None', markersize=10, label=f'Station count: ≥{len(markers)}')
    )

# Add Global Legend
#ax.legend(handles=legend_elements, loc='lower left', fontsize=12, title='Legend', frameon=True)
#fig.legend(handles=legend_elements, loc='lower center', ncol=3, fontsize=12, frameon=True)

# Set Global Labels
plt.xlabel('Longitude', fontsize=14)
plt.ylabel('Latitude', fontsize=14)
#plt.title('Cyclonic and Anti-Cyclonic Eddies with Stations DOY 52-81', fontsize=16, pad=20)

# Adjust Layout
plt.tight_layout(rect=[0, 0.03, 1, 0.95])

# Show Plot
plt.show()
