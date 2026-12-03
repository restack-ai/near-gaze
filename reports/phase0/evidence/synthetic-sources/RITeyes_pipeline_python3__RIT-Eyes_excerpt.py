# Excerpts from RIT-Eyes.py in https://github.com/dhrushit-RIT/RITeyes_pipeline_python3 (default branch, last commit 52aabda 2021-12-06); repository has no license file (GitHub license field: null).
# Lines 1-140, 200-260, 455-475, 550-566, 785-870 kept verbatim, with line numbers removed.

'''
Copyright (c) 2021 RIT  
G. J. Diaz (PI), R. J. Bailey, J. B. Pelz
N. Nair, A. Romanenko, A. K. Chaudhary
'''

import bpy
import math
import random
import numpy as np
import os
import pdb
import sys
import argparse
import pickle
import mathutils

if '--' in sys.argv:
    argv = sys.argv[sys.argv.index('--') + 1:]

# Define parameters such as head model, total number of images to render, rendering storage location and gaze vectors.
# The gaze vectors can be random or loaded from a pickle file .
# Note: (1) head model should have pupil_blend and texture files (Folder structure ./static_model/{head_model_id}/{head_model_id}.pupil_blend & Textures 

#We can share the head models used in our pipeline only after the sponsor licenses the head models, as described in the SOW.
#Head model can be purchased here https://www.3dscanstore.com/3d-head-models/female-retopologised-3d-head-models/male-female-3d-head-model-24xbundle
parser = argparse.ArgumentParser()

#########################################################################################################################################################################
# Define setup parameters/details
parser.add_argument('--model_id', help='Choose a head model (1-24)',default='3')
parser.add_argument('--number', type=str,help='total number of images)',default= 100) ##Only used for random static image renderings
parser.add_argument('--data_source', type=str,help='Provide a source in pickle file. Else choose random or sequential',default='random' )
parser.add_argument('--data_source_path', type=str,help='Select data source path for pickle file',default=None)
parser.add_argument('-inp', help='output file',default='./giw_small') ##To specify where to save the rendered images and mask
parser.add_argument('--start', type=str,help='start frame',default='1' )
parser.add_argument('--end', type=str,help='end frame',default='10000') # While sequential rendering if you need a specific portion of the video to rendered you can specify the start and end index
parser.add_argument('--gpu', type=str,help='GPU ids to use',default='0,1,2,3' )
parser.add_argument('--output_file', type=str,help='Please make sure that there are duplicates',default='mark2')

#########################################################################################################################################################################
# Define control parameters
# Since our base model design has two IR leds: define its location (in cm) and illumination energy (0 means OFF) 
parser.add_argument('--light_1_loc', type=str,help='Location of the light source1 from camera',default='-0.5,0.5,0.5')
parser.add_argument('--light_2_loc', type=str,help='Location of the light source2 from camera',default='-0.5,-0.5,0.5')
parser.add_argument('--light_1_energy', type=str,help='Light source 1 energy',default=120)
parser.add_argument('--light_2_energy', type=str,help='Light source 2 energy',default=0)

# Define camera properties (for sequential it is better to fix the camera position. Wide range of parameters can be provided for static renderings.
# --camera_distance     : Specify the range of the camera distance to be moved from the tip of the eye in cm .
# --camera_azimuthal    : The range of camera horizontal movement in degrees.
# --camera_elevation    : The range of camera vertical movement in degrees.
# --camera_location     : Specify the location of the camera in cm from the eye center.

parser.add_argument('--camera_focal_length', type=str,help='Focal length of the camera',default=50)
parser.add_argument('--camera_distance', type=str,help='Range of camera distance of the eye from the tip of the eye [from,to]',default='4,5')
parser.add_argument('--camera_azimuthal', type=str,help='Range of camera horizontal movement in degrees [from ,to] ',default='-55,-65')
parser.add_argument('--camera_elevation', type=str,help='Range of camera vertical movement in degrees [from ,to] (+ve means down and -ve means up)',default='20,30')
parser.add_argument('--camera_location', type=str,help='Location of the camera',default='20,30')

#########################################################################################################################################################################
##Define eye related details
parser.add_argument('--pupil', type=str,help='pupil size variation from 1 mm to 4 mm radius',default='1,3')
# Define cornea shape. We intially have 3 cornea shape from the mathematical equation
parser.add_argument('--cornea', type=str,help='Has to be a value from 0,1,2,sphere (as a list of strings)',default='0,1,2') # If using multiple cornea then it should be strings separated by comma eg: 0,1,2
# Define iris textures pattern to be used for renderings
parser.add_argument('--iris_textures', type=str,help='Possible options 1-9',default='1,2,3,4,5,6,7,8,9')
# Define sclera textures
parser.add_argument('--sclera_textures', type=str,help='Possible options 1-4',default='1,2,3,4')
# Sequential data type
parser.add_argument('--seq_type', type=str,help='Has to be a list of values from 1 to 4',default='all')
# Select samples of images with glasses
# Specify the percentage of images that require glasses.
# 0 means no images will have glasses
# 50% means out of 2000 image 1000 images will have glasses
# 100% means all the images will have glasses
parser.add_argument('--glass', type=str,help='Percentage of glasses (value from 0 to 100)',default=0)
# Special circumstances if you need images with:
#--no_cornea      : Render images without cornea.
#--no_reflection  : Render images without reflection.
parser.add_argument('--no_cornea',type=str,help='Hides cornea in all renderings')
parser.add_argument('--no_reflection',type=str,help='Hides reflections in all renderings')
# --eye_elevation    : Only for static image rendering. The range of eye vertical rotation in degrees(-ve means up and + means down ). Should be in from,to format.
# --eye_azimuthal    : Only for static image rendering. The range of eye horizontal rotation in degrees (-ve means left and + means right ). Should be in from,to format.
parser.add_argument('--eye_elevation', type=str,help='Eye pose elevation (from (up, to (down)))',default='-20,20')
parser.add_argument('--eye_azimuthal', type=str,help='Eye pose azhimuthal (from (left, to (right)))',default='-20,20')

#########################################################################################################################################################################
args = parser.parse_args(argv)
gt={'camera_3d_center':[],'camera_distance':[],'iris_loc':[],'eye_loc':[],'gaze_angle_az':[],'gaze_angle_el':[],'ortho_scale':[],'cam_az':[],'cam_el':[],'glasses':[],'pupil':[],'eye_lid':[],'iris_rot':[],'left_corner':[],'right_corner':[],'sclera':[],'cam_focal_length':[],'cam_sensor_size':[],'iris_texture':[],'light1_loc':[],'light2_loc':[],'light1_az':[],'light1_el':[],'light2_az':[],'light2_el':[],'sclera_texture':[],'sclera_dark':[],'glass_loc':[],'glass_rot':[],'target':[],'cornea':[]}
sys.path=[]
sys.path.append('./blender-2.82a-linux64/2.82/scripts/startup')
sys.path.append('./blender-2.82a-linux64/2.82/scripts/modules')
sys.path.append('./blender-2.82a-linux64/2.82/scripts/freestyle/modules')
sys.path.append('./blender-2.82a-linux64/2.82/scripts/addons/modules')
sys.path.append('./blender-2.82a-linux64/2.82/python/lib/python3.7')
sys.path.append('./blender-2.82a-linux64/2.82/python/lib/python3.7/site-packages')
print("---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------")

#########################################################################################################################################################################
# This convert functions converts/filters the arguments specified into blender specific format.
def convert(x):
    x=x.replace(" ","")
    if '-' in x:
        return float(x[1:])*-1
    else:

        return float(x)
      
#Objects are generated by the user through blender  
model=args.model_id
number=int(args.number)

camera=bpy.data.objects['Camera']   #camera as objects (location, angle)
cam=bpy.data.cameras['Camera']      #camera intrinsic properties

#allows to select perspective or orthographic projection
cam.type='PERSP'
empty=bpy.data.objects['Empty']
eye=bpy.data.objects["Eye.Wetness"]
iris=bpy.data.objects["EyeIris"]
sclera=bpy.data.objects["Sclera"]
glass=bpy.data.objects["Sunglasses"]

#define ashperical parameters. More parameters can be added here. (We use only three)
c1=bpy.data.objects["63"] 
c2=bpy.data.objects["75"]
c3=bpy.data.objects["87"]
sphere=bpy.data.objects["sphere"]
wet=bpy.data.materials['Eye_Wetness_01']
inp = args.inp
sclera_mat=bpy.data.materials['Sclera material.000']
skin=bpy.data.materials['skin']

#Lamp energy set as 4mW=40
l1=bpy.data.objects['Lamp.001']
l2=bpy.data.objects['Lamp']
l1.data.type = 'AREA'
l2.data.type = 'AREA'

[...]

#########################################################################################################################################################################
# Camera Distance from
closest_camera_distance=args.camera_distance[0]
# Camera Distance to 
farthest_camera_distance=args.camera_distance[1]

# pupil size from (0 to 1 means 1mm to 4mm)
pupil_min=(args.pupil[0]-1)/3
# pupil size to
pupil_max=(args.pupil[1]-1)/3

cor=args.cornea*number              
output=args.output_file
if_glass=[0]*number
for x in range(number*args.glass//100):
    if_glass[x]=1
    

#inserting keyframes is necessary for setting different positions and model states over time. This timeline is then rendered as separate frames.
def keyframe():
    for i in range(-1,number):
        print('Keyframing: ',i)
        # camera distance from 1 cm to 3 cm
        r = random.uniform(closest_camera_distance,farthest_camera_distance)
        
        # azimuthal
        phi = random.uniform(90+args.camera_azimuthal[0],90+args.camera_azimuthal[1])
        # elevation
        theta = random.uniform(90+args.camera_elevation[0],90+args.camera_elevation[1])

        # calculating camera location 
        x=r*math.sin(math.radians(theta))*math.cos(math.radians(phi))
        y=r*math.sin(math.radians(theta))*math.sin(math.radians(phi))
        z=r*math.cos(math.radians(theta))
        
        # camera location based on distance and angle
        camera.location[0] = x
        camera.location[1] = -1-y
        camera.location[2] = z
        
        # camera target 1 mm vertically and horizontally : Adding noise to the camera location
        empty.location[0] = random.uniform(-0.5,0.5)
        empty.location[1] = -1
        empty.location[2] = random.uniform(-0.5,0.5)
        
        eye.rotation_euler[0] = math.radians(90)+math.radians(random.uniform(args.eye_elevation[0],args.eye_elevation[1]))
        eye.rotation_euler[2] = math.radians(random.uniform(args.eye_azimuthal[0],args.eye_azimuthal[1]))
        # pupil size from 1mm to 3 mm
        bpy.data.meshes['Roundcube.000'].shape_keys.key_blocks["Pupil contract"].value = random.uniform(pupil_min,pupil_max)
        
        # iris and sclera rotation (Any value from 0 , 360)
        iris.rotation_euler[2] = random.uniform(0,6.28319)
        sclera.rotation_euler[2] = random.uniform(0,6.28319)
        
        # Making sclera dark
        sclera_mat.node_tree.nodes["sclera_dark"].inputs[0].default_value = random.uniform(0,0.8)    
    
        # select with or without glasses.
        if if_glass[i] == 1:
            glass.hide_render = False
[...]


##Renders sequential data
def seq_render():
    import bpy
    preferences = bpy.context.preferences
    cycles_preferences = preferences.addons["cycles"].preferences
    cuda_devices, opencl_devices = cycles_preferences.get_devices()
    device_type = "CUDA"
    print("USING THE FOLLOWING GPUS:")
    devices=[]
    cycles_preferences.compute_device_type = device_type
    for x in range(len(cycles_preferences.devices)):
        if cycles_preferences.devices[x] in cuda_devices:
            devices.append(cycles_preferences.devices[x])
    for x in range(len(devices)):
        print(devices[x].name)
        devices[0].use = True 

    # pickle file name for sequential rendering
    p=args.data_source_path
[...]
    eye.rotation_mode='XYZ'
    #head.rotation_mode='XYZ'
    s = bpy.context.scene

    # Image resolution
    s.render.resolution_x = 640
    s.render.resolution_y = 480

    # Rendering tile size
    s.render.tile_x = 640
    s.render.tile_y = 480


    s.cycles.device = 'GPU'
    s.render.image_settings.file_format='TIFF'

    # Loading all textures
[...]
    loc=bpy.context.scene.cursor.location
    
    #camera matrix
    gt['cam_focal_length'].append(cam.lens)
    gt['cam_sensor_size'].append(cam.sensor_width)
    gt['camera_3d_center'].append(np.array(loc))
    gt['camera_distance'].append(math.sqrt(math.pow(loc[0],2)+math.pow(loc[2],2)+math.pow(-loc[1]-1,2)))
    camera.select_set(False)
    bpy.ops.object.select_all(action='DESELECT')
    
    #iris data
    iris=bpy.data.objects['EyeIris']
    iris.select_set(True)
    bpy.ops.view3d.snap_cursor_to_selected(override)
    iris_loc=bpy.context.scene.cursor.location
    gt['iris_loc'].append([iris_loc[0],iris_loc[1],iris_loc[2]])    
    gt['iris_rot'].append([iris.rotation_euler[0],iris.rotation_euler[1],iris.rotation_euler[2]])
    gt['iris_texture'].append(a[i])
    iris.select_set(False)
    
    #light data
    l1.select_set(True)
    bpy.ops.view3d.snap_cursor_to_selected(override)
    l1_loc=bpy.context.scene.cursor.location
    gt['light1_loc'].append([l1_loc[0],l1_loc[1],l1_loc[2]])    
    l1.select_set(False)
    bpy.ops.object.select_all(action='DESELECT')
    
    l2.select_set(True)
    bpy.ops.view3d.snap_cursor_to_selected(override)
    l2_loc=bpy.context.scene.cursor.location
    gt['light2_loc'].append([l2_loc[0],l2_loc[1],l2_loc[2]])    
    l2.select_set(False)
    bpy.ops.object.select_all(action='DESELECT')
    
    #target
    t=bpy.data.objects['Empty']
    t.select_set(True)
    bpy.ops.view3d.snap_cursor_to_selected(override)
    target=bpy.context.scene.cursor.location
    gt['target'].append(np.array(target))
    
    #camera angles
    c=np.array(target)-gt['camera_3d_center'][-1]
    c=c/np.sqrt(np.sum(c**2))
    gt['cam_az'].append(math.degrees(math.atan2(c[1],c[0]))+90)
    gt['cam_el'].append(math.degrees(math.atan2(c[2],np.sqrt(c[0]**2+c[1]**2))))
    
    #light1 angles
    c=np.array(target)-gt['light1_loc'][-1]
    c=c/np.sqrt(np.sum(c**2))
    gt['light1_az'].append(math.degrees(math.atan2(c[1],c[0]))+90)
    gt['light1_el'].append(math.degrees(math.atan2(c[2],np.sqrt(c[0]**2+c[1]**2))))
    
    #light2 angles
    c=np.array(target)-gt['light2_loc'][-1]
    c=c/np.sqrt(np.sum(c**2))
    gt['light2_az'].append(math.degrees(math.atan2(c[1],c[0]))+90)
    gt['light2_el'].append(math.degrees(math.atan2(c[2],np.sqrt(c[0]**2+c[1]**2))))
    
    t.select_set(False)
    bpy.ops.object.select_all(action='DESELECT')
    
    #Sclera data
    sclera=bpy.data.objects['Sclera']
    sclera.select_set(True)
    gt['sclera_dark'].append(sclera_mat.node_tree.nodes["sclera_dark"].inputs[0].default_value)
    gt['sclera'].append([sclera.rotation_euler[0],sclera.rotation_euler[1],sclera.rotation_euler[2]])
    gt['sclera_texture'].append(b[i])
    sclera.select_set(False)
    
    bpy.ops.object.select_all(action='DESELECT')
    
    eye=bpy.data.objects['Eye.Wetness']
    eye.select_set(True)
    bpy.ops.view3d.snap_cursor_to_selected(override)
    eye_loc=bpy.context.scene.cursor.location

    gt['eye_loc'].append([eye_loc[0],eye_loc[1],eye_loc[2]])    
    gt['gaze_angle_az'].append(math.degrees(eye.rotation_euler[2]))
    gt['gaze_angle_el'].append(math.degrees(eye.rotation_euler[0])-90)
    eye.select_set(False)
    bpy.ops.object.select_all(action='DESELECT')
    
    if bpy.data.objects["Sunglasses"].hide_render:
        gt['glasses'].append(0)
