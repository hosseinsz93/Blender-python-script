# trace generated using paraview version 5.7.0-RC2

#### import the simple module from the paraview
import os
from paraview.simple import *

paraview.simple._DisableFirstRenderCameraReset()

# Function to apply a specific colormap preset
def apply_colormap_preset(slice_obj, preset_name):
    # Get the color transfer function for the 'UU' array
    lut = GetColorTransferFunction('UU')
    lut.ApplyPreset('Jet', True) # color map
    lut.RescaleTransferFunction(0.1, 2.0) # velocity range
    slice_display = GetDisplayProperties(slice_obj)
    slice_display.LookupTable = lut
    # Show scalar bar
    slice_display.SetScalarBarVisibility(GetActiveViewOrCreate('RenderView'), True)
    Render()

# Function to export the slice with its colormap
def export_slice(slice_obj, export_path):
    # Hide all sources except the slice
    view = GetActiveViewOrCreate('RenderView')
    view.ResetCamera()

    for source in GetSources().values():
        if source == slice_obj:
            Show(source)
        else:
            Hide(source)

    view.AxesGrid.Visibility = 0
    view.OrientationAxesVisibility = 0

    Render()
    # Export the slice to an x3d file
    ExportView(export_path, view=view, ExportColorLegends=1)
    print(f'Exported slice to: {export_path}')

# Function to delete previous ParaView objects
def delete_previous_objects():
    #Iterate over all sources in the pipeline and delete them
    for source in list(GetSources().values()):
        Delete(source)
        del source
    print('Deleted previous ParaView objects.')

#### Function to import files and delete the previous one
def import_files(directory, output_directory, start=1100, step=100, max_files=None): # start step
    ## Initialize variable to keep track of the previous reader
    #previous_reader = None
    #previous_slice = None
    #previous_cell_to_point = None

    # Initialize timestep
    timestep = start

    # Loop through and generate filenames
    file_count = 0
    while True:
        # Stop if max_files is specified and reached
        if max_files is not None and file_count >= max_files:
            break

        # Generate filename with 6 digits, padded with zeros
        filename = f'Result{timestep:06d}.plt'
        file_path = os.path.join(directory, filename)

        # Check if file exists
        if not os.path.exists(file_path):
            print(f'File not found: {file_path}')
            break

        # Delete previous Paraview objects before loading new data
        delete_previous_objects()

        # Load the file (assuming it's a format supported by Paraview)
        reader = OpenDataFile(file_path)
        
        # Apply cell and point arrays if available
        reader.PointArrayStatus = ['X', 'Y', 'Z']
        reader.CellArrayStatus = ['UU']

        # Update the reader to apply the arrays
        reader.UpdatePipeline()

        # Perform CellData to PointData conversion
        #cell_to_point = CellDatatoPointData(Input=reader)        

        # Add Slice function and set its properties
        slice1 = Slice(Input=reader)        
        #slice1 = Slice(Input=cell_to_point)
        slice1.SliceType.Normal = [0.0, 0.0, 1.0] # Slice normal in z-direction
        slice1.SliceType.Origin = [14.0967, -9.5, 0.433] 
        
        ## Toggle interactive widget visibility
        #HideInteractiveWidgets(proxy=slice1.SliceType)

        # Apply threshold on slice data
        threshold1 = Threshold(registrationName='Threshold1', Input=slice1)
        threshold1.Scalars = ['CELLS','UU']
        threshold1.LowerThreshold = 0.001
        threshold1.UpperThreshold = 10.0
        #UpdatePipeline(time=0.0, proxy=threshold1)

        #Convert cell data to point data
        cellDatatoPointData1 = CellDatatoPointData(registrationName='CellDatatoPointData1', Input=threshold1)
        cellDatatoPointData1.CellDataArraytoprocess = ['UU']
        UpdatePipeline(proxy=cellDatatoPointData1)

        #Render()
        #Render()

        ## Set color range from 0.1 to 2.6
        #cellDatatoPointData1Display = GetDisplayProperties(cellDatatoPointData1)
        #slice1Display.ColorArrayName = ('CELLS','UU')
        #cellDatatoPointData1.ColorArrayName = ('POINTS', 'UU')
        #cellDatatoPointData1.SetScalarBarVisibility(None, True)

        #apply_colormap_preset(cellDatatoPointData1, 'JET')
        # Apply colormap preset and set display properties for coloring by 'UU'
        apply_colormap_preset(cellDatatoPointData1,'JET')
        cellDatatoPointData1_display = GetDisplayProperties(cellDatatoPointData1)
        cellDatatoPointData1_display.ColorArrayName = ('POINTS','UU')
        cellDatatoPointData1_display.LookupTable = GetColorTransferFunction('UU')
        cellDatatoPointData1_display.SetScalarBarVisibility(GetActiveViewOrCreate('RenderView'), True)

        Show(cellDatatoPointData1)
        Render()
        
        #if previous_reader is not None:
        #    Hide(previous_reader)
        #if previous_cell_to_point is not None:
        #    Hide(previous_cell_to_point)
        #if previous_slice is not None:
        #    Hide(previous_slice)
        
        
        
        #for view in GetViews():
        #    if view != GetActiveViewOrCreate('RenderView'):
        #        Hide(view)
        
        #HideInteractiveWidgets(proxy=slice1.SliceType)      

        #Render()

        # Export the slice to X3D
        if not os.path.exists(output_directory):
            os.makedirs(output_directory)
        x3d_filename = os.path.join(output_directory, f'slice_{timestep:06d}.x3d')
        export_slice(cellDatatoPointData1, x3d_filename)

        print(f'Exported slice to: {x3d_filename}')

        # Clear the previous reader if it exists
        #if previous_slice is not None:
        #    Delete(previous_slice)
        #    del previous_slice

        #if previous_cell_to_point is not None:
        #    Delete(previous_cell_to_point)
        #    del previous_cell_to_point

        #if previous_reader is not None:
        #    Delete(previous_reader)
        #    del previous_reader
        
        # Update the previous objects references
        #previous_slice = slice1
        ##previous_cell_to_point = cell_to_point
        #previous_reader = reader

        # Increment timestep and file count
        timestep += step
        file_count += 1

# Specify the directory containing the result files
input_directory = '/gpfs/scratch/maksen/Porthsmouth_Bathymetry/run/turbine-farm/run/array2'

output_directory = '/gpfs/scratch/maksen/Porthsmouth_Bathymetry/run/turbine-farm/run/array2/blender/'

# Call the function to import files
import_files(input_directory, output_directory, max_files=52) ###