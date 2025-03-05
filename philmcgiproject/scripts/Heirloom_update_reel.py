sequence_number = "Sc9999"

###  --------------------------------------------------------------------------- ###

print(f"\n\n ------------ >>> Inside Heirloom Update Reels \n\n")

###  --------------------------------------------------------------------------- ###

#
#
#
#
#

###  --------------------------------------------------------------------------- ###

# ### Importing Modules
import os, sys, glob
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
project_name = "HL"
project = Project.objects.get(code=project_name)

print(f"\n ------------ >>> Database project code : {project} \n")

###  --------------------------------------------------------------------------- ###
# ### Kitsu login

gazu_token, client = login_kitsu()

kp = KitsuModule()
kp.client = client

kp.project = project_name
kp.sequence = sequence_number

shot_array = gazu.shot.all_shots_for_sequence(kp.sequence, client=client)
shot_list = [sh["name"] for sh in shot_array]

print(f"\n ------------ >>> Connected to kitsu database of : {kp.project["name"]} \n")

for shot_number in shot_list:

    print(f" \n ------ >>> Inside {project_name} : {sequence_number} : {shot_number}")

    #### Check if sequence and shot exists on kitsu, else create new
    kp.sequence = sequence_number
    kp.shot = shot_number

    reel_number = kp.shot["data"]["reel"].replace("R", "REEL")

    #### ---------------------------------
    #### Create / Update database entries
    sequence_obj = Sequence.objects.filter(sequence_number=sequence_number, project_id=project)
    if sequence_obj.exists():
        sequence_obj = sequence_obj.first()

    shot_obj = Shot.objects.filter(sequence_id=sequence_obj, shot_number=shot_number)
    if shot_obj.exists():
        shot_obj = shot_obj.first()
        if shot_obj.reel_number != reel_number:
            shot_obj.reel_number = reel_number
            shot_obj.save()
        



    








