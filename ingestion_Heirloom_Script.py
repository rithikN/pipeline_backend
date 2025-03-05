# ### Importing Modules
import os, sys, glob
import django
from datetime import datetime

from pathlib import Path
from pprint import pprint



os.environ.setdefault("DJANGO_SETTINGS_MODULE", "pcgi_production_pipeline.settings")
print("Hello World")
# django.setup()

from project.models import Project, Sequence, Shot

print("Hello World2")

project_code            = "HL"
sequence_to_be_ingested = [] 
shots_to_be_ingested    = []




source_folder = r"H:\Data_IO\20250215\Ingestion_test"
get_file_list = [Path(file) for file in glob.glob(f"{source_folder}/*.mp4")]
project = Project.objects.get(code=project_code)

print("Current Project Is")
print(project)

# for file_item in get_file_list:
#     print(file_item)
#     print(os.path.basename(file_item))
#     filename  = os.path.basename(file_item)
#     project_code, sequence_number, shot_number   = os.path.splitext(filename)[0].split("_")

#     current_sequence = Sequence.objects.get_or_create(sequence_number=sequence_number, project_id=project)
    
#     if not current_sequence.kitsu_sequence_slug  or  current_sequence.kitsu_sequence_slug != "Your Kitsu Slug":
#         current_sequence.kitsu_sequence_slug = "Assign the Kitsu Slug Here"
#         current_sequence.title = f"Scene_No_{current_sequence.sequence_number[2:10].strip()}"
#         current_sequence.start_date = datetime.now().date()
#         current_sequence.save()
    
#     current_shot  = Shot.objects.get_or_create(sequence_id= current_sequence, shot_number=shot_number)
    
#     if not current_shot.kitsu_sequence_slug or current_shot.kitsu_sequence_slug != "Your Kitsu Slug":
#         current_shot.kitsu_sequence_slug = "Assign the Kitsu Slug Here"
#         # current_shot.duration = "Shot Duration"
#         # current_shot.start_frame = "Start Frame"
#         # current_shot.end_frame = "End Frame"
#         current_shot.save()
        



    








