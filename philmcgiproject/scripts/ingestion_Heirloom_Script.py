###  --------------------------------------------------------------------------- ###

print(f"\n\n ------------ >>> Inside Heirloom Ingestion Script \n\n")

# ### Changing Variables
source_folder = r"H:\Data_IO\20250215\Ingestion_test"

###  --------------------------------------------------------------------------- ###

#
#
#
#
#

###  --------------------------------------------------------------------------- ###

# ### Importing Modules
import os, sys, glob, subprocess
import django
from datetime import datetime

from pathlib import Path
from pprint import pprint

import gazu

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "pcgi_production_pipeline.settings")

from project.models import Project, Sequence, Shot
from userauth.kitsu_service import login_kitsu, KitsuModule

import warnings
warnings.filterwarnings("ignore")   ### Turns off 'Insecure Request Warning' in the console

###  --------------------------------------------------------------------------- ###
# ### Fixed Variables
RCLONE = "../ext_utility/rclone/rclone.exe"

project_name = "HL"

sequence_to_be_ingested = [] 
shots_to_be_ingested    = []

get_file_list = [Path(file) for file in glob.glob(f"{source_folder}/*.mp4")]
project = Project.objects.get(code=project_name)

print(f"\n ------------ >>> Database project code : {project} \n")

###  --------------------------------------------------------------------------- ###
# ### Kitsu login
gazu_token, client = login_kitsu()

kp = KitsuModule()
kp.client = client

kp.project = project_name

print(f"\n ------------ >>> Connected to kitsu database of : {kp.project["name"]} \n")

for file_item in get_file_list:
    filename  = os.path.basename(file_item)
    project_name, sequence_number, shot_number   = os.path.splitext(filename)[0].split("_")

    print(f" \n ------ >>> Inside {project_name} : {sequence_number} : {shot_number}")

    #### Check if sequence and shot exists on kitsu, else create new
    kp._create_new_sequence = True
    kp._create_new_shot = True
    kp.sequence = sequence_number
    kp.shot = shot_number

    #### Upload animatics
    kp.task_type = "animatic2d"
    kp.task_status = "INPUT"
    kp.comment = ""
    kp.preview_version = 1
    kp.preview = file_item
    # print(file_item)
    # print(kp._is_preview)
    # print(kp.preview)

    #### ---------------------------------
    #### Create / Update database entries

    sequence_obj = Sequence.objects.filter(sequence_number=sequence_number, project_id=project)
    if sequence_obj.exists():
        sequence_obj = sequence_obj.first()
        if sequence_obj.kitsu_sequence_slug != kp.sequence["id"]:
            sequence_obj.kitsu_sequence_slug = kp.sequence["id"]
            sequence_obj.save()
    else:
        sequence_obj = Sequence.objects.create(sequence_number=sequence_number, project_id=project, kitsu_sequence_slug=kp.sequence["id"])
        sequence_obj.title = f"Scene_No_{sequence_obj.sequence_number[2:10].strip()}"
        sequence_obj.start_date = datetime.now().date()
        sequence_obj.slug = f"{project}_{sequence_number}"
        sequence_obj.save()

    shot_obj = Shot.objects.filter(sequence_id=sequence_obj, shot_number=shot_number)
    if shot_obj.exists():
        shot_obj = shot_obj.first()
        if shot_obj.kitsu_shot_slug != kp.shot["id"]:
            shot_obj.kitsu_shot_slug = kp.shot["id"]
            shot_obj.save()
    else:
        shot_obj = Shot.objects.create(sequence_id=sequence_obj, shot_number=shot_number, kitsu_shot_slug=kp.shot["id"])
        shot_obj.start_date = datetime.now().date()
        shot_obj.save()

    #### ---------------------------------
    #### Create empty folder structure
    server_path = r"H:\Heirloom_Server\sequences"
    source = f"{server_path}\sc0000\HL_sc0010_sh0010"
    target = f"{server_path}\{sequence_number}\HL_{sequence_number}_{shot_number}"
    process = [str(RCLONE), "copy", source, target, "--exclude", "*.*", "--create-empty-src-dirs"]
    subprocess.run(process)
        



    








