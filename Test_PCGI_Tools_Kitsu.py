import os, sys, datetime
import json

# sys.path.append(r"\\10.10.10.54\python_packages")
# sys.path.append(r"\\10.10.10.54\python_packages\gazu-0.10.14")
import gazu
from gazu import client as raw
default_client = raw.default_client

import logging
logging.basicConfig(level=logging.WARNING)

import warnings
warnings.filterwarnings("ignore")   ### Turns off 'Insecure Request Warning' in the console

###  --------------------------------------------------------------------------- ###

###### Defining Kitsu login details : 
### PCGI Kitsuhost
PCGI_Kitsu_details = {
    'host': 'https://10.10.10.115/api', 
    'username': 'shiva.bot@philmcgi.com', 
    'password': 'abc.123', 
    'server_name': 'PCGI Kitsu'
    }


###  -------------------------------------------------------------------------------------- ###

def sutraToken():
    print(f" ------ >>> Inside sutraToken")
    host = PCGI_Kitsu_details["host"]
    user = PCGI_Kitsu_details["username"]
    password = PCGI_Kitsu_details["password"]

    sutra_token_for_today = r'\\10.10.10.54\python_packages\repo_QT\pcgi_tools\pcgi_tools\sutra_token\sutra_token_{}.json'.format(datetime.date.today())

    if not os.path.isfile(sutra_token_for_today):
        print(f" ------ >>> Generating Sutra token for today")
        gazu.set_host(host)
        gazu_tokens = gazu.log_in(user, password)
        gazu_tokens_json = json.dumps(gazu_tokens)
        with open(sutra_token_for_today, "w") as token_id:
            token_id.write(gazu_tokens_json)
    # login with the token.
    with open(sutra_token_for_today, 'r') as token_id:
        gazu_tokens = json.load(token_id)
    return gazu_tokens

def connectKitsuServer(kitsu_details, username="", password="", client=default_client):
    '''
    ### >>> Connect to any Kitsu server :
    ###     >>> Kitsu server details (type : dict)
    ###     >>> username, password (type : string) [OPTIONAL]
    ###     >>> Client [OPTIONAL]
    '''
    print(" ------------------------------------------------------------------------")
    print(f" ------ >>> Inside connectKitsuServer")
    server_name = kitsu_details['server_name']
    _HOST = kitsu_details['host']

    if username !="":
        _USER = username
    else:
        _USER = kitsu_details['username']
    
    if password !="":
        _PASSWORD = password
    else:
        _PASSWORD = kitsu_details['password']

    client_session = gazu.client.create_client(_HOST)

    print(f" ------ >>> Connecting to Kitsu")

    if "PCGI" in server_name:
        gazu_tokens = sutraToken()
        gazu.client.set_tokens(gazu_tokens, client=client_session)
        gazu.client.set_host(_HOST, client=client_session)
        gazu.set_host(_HOST)
        gazu.log_in(_USER, _PASSWORD)
    else:
        gazu_tokens = gazu.log_in(_USER, _PASSWORD, client=client_session)
        gazu.client.set_tokens(gazu_tokens, client=client_session)
        gazu.client.set_host(_HOST, client=client_session)
        gazu.set_host(_HOST)

    # gazu.set_host(_HOST)
    # gazu.log_in(_USER, _PASSWORD)
    print(f" ------ >>> Successfully logged in to {server_name} server")

    return client_session

### How to use :
# pcgi_server = connectKitsuServer(PCGI_Kitsu_details)
# print(pcgi_server)

###  -------------------------------------------------------------------------------------- ###


### --------- >>> Team Members : 

def team_members_get_all(client=default_client):
    '''
    ### >>> Get details of all team members
    '''
    return gazu.person.all_persons(client=client)

def team_member_get_by_name(team_member_name, client=default_client):
    '''
    ### >>> Retrieve team member details by name :
    ###     >>> Name of team member (type : string)
    '''
    return gazu.person.get_person_by_full_name(team_member_name, client=client)

def team_member_get_by_email(email_id, client=default_client):
    '''
    ### >>> Retrieve team member details by email id :
    ###     >>> Email ID of team member (type : string)
    '''
    return gazu.person.get_person_by_email(email_id, client=client)

### How to use : 
# connectKitsuServer(PCGI_Kitsu_details)
# # team_details_of_all_members = team_members_get_all()
# # print(f" ------ >>> Number of team members on Kitsu Server : {len(team_details_of_all_members)}")

# team_member_details_by_name = team_member_get_by_name("Aditya Hegade")
# print(f" ------ >>> Details of Aditya Hegade on Kitsu : {team_member_details_by_name}")

# team_member_details_by_id = team_member_get_by_email("aditya.h@philmcgi.in")
# print(f" ------ >>> Details of aditya.h on Kitsu : {team_member_details_by_id}")

###  -------------------------------------------------------------------------------------- ###


### --------- >>> Projects : 
### Defining functions :

def project_details_get_all(client=default_client):
    '''
    ### >>> Get details of all Projects on Kitsu Server
    '''
    return gazu.project.all_projects(client=client)

def project_details_get_all_open(client=default_client):
    '''
    ### >>> Get details of all Open Projects on Kitsu Server
    '''
    return gazu.project.all_open_projects(client=client)

def project_details_get_by_name(project_name, client=default_client):
    '''
    ### >>> Get Project Details by name :
    ###     >>> Name of Project (type : string)
    '''
    return gazu.project.get_project_by_name(project_name, client=client)

def project_details_create_new(project_name, client=default_client):
    '''
    ### >>> Create new Project by name :
    ###     >>> Name of Project (type : string)
    '''
    return gazu.project.new_project(project_name, client=client)

### How to use : 
connectKitsuServer(PCGI_Kitsu_details)
# get_all_project_details = project_details_get_all()
# print(f" ------ >>> Number of all Projects on Kitsu Server : {len(get_all_project_details)}")

get_open_project_details = project_details_get_all_open()
print(f" ------ >>> Number of OPEN projects on Kitsu Server : {len(get_open_project_details)}")

# PGB_project_details = project_details_get_by_name("PGB")
# print(f" ------ >>> Details of PGB project : {PGB_project_details}")


###  -------------------------------------------------------------------------------------- ###
###
### ------------ >>> Epi, Seq, Shots in a project :
###

def project_get_all_episodes(project_name, client=default_client):
    '''
    ### >>> Get details of all Episodes in a Project :
    ###     >>> Input : Name of Project (type : string)
    '''
    project_details = project_details_get_by_name(project_name, client=client)
    return gazu.shot.all_episodes_for_project(project_details, client=client)

def project_get_all_sequences(project_name, client=default_client):
    '''
    ### >>> Get details of all Sequences in a Project :
    ###     >>> Input : Name of Project (type : string)
    '''
    project_details = project_details_get_by_name(project_name, client=client)
    return gazu.shot.all_sequences_for_project(project_details, client=client)

def project_get_all_shots(project_name, client=default_client):
    '''
    ### >>> Get details of all Shots in a Project :
    ###     >>> Input : Name of Project (type : string)
    '''
    project_details = project_details_get_by_name(project_name, client=client)
    return gazu.shot.all_shots_for_project(project_details, client=client)

### How to use : 
# connectKitsuServer(PCGI_Kitsu_details)

# PGB_all_episodes = project_get_all_episodes("PGB")
# print(f" ------ >>> Number of episodes in Piggy Builders : {len(PGB_all_episodes)}")

# PGB_all_sequences = project_get_all_sequences("PGB")
# print(f" ------ >>> Number of sequences in Piggy Builders : {len(PGB_all_sequences)}")

# PGB_all_shots = project_get_all_shots("PGB")
# print(f" ------ >>> Number of shots in Piggy Builders : {len(PGB_all_shots)}")

###
### ------------ >>> Episode :
###

def episode_get_by_name(project_name, episode_name, client=default_client):
    '''
    ### >>> Get Episode details by name :
    ###     >>> Input : Name of Project (type : string)
    ###     >>> Input : Episode name (type : string)
    '''
    project_details = project_details_get_by_name(project_name, client=client)
    return gazu.shot.get_episode_by_name(project_details, episode_name, client=client)

def episode_get_by_shot_id(shot_id, client=default_client):
    '''
    ### >>> Get episode details by shot id :
    ###     >>> Input : shot id
    '''
    return gazu.shot.get_episode(shot_id, client=client)

def episode_get_all_sequences(project_name, episode_name, client=default_client):
    '''
    ### >>> Get details of all Sequences in an Episode :
    ###     >>> Input : Name of Project (type : string)
    ###     >>> Input : Name of Episode (type : string)
    '''
    episode_details = episode_get_by_name(project_name, episode_name, client=client)
    return gazu.shot.all_sequences_for_episode(episode_details, client=client)

def episode_create_new(project_name, episode_name, client=default_client):
    '''
    ### >>> Create new Episode by Name :
    ###     >>> Input : Name of Project (type : string)
    ###     >>> Input : Name of Episode (type : string)
    '''
    project_details = project_details_get_by_name(project_name, client=client)
    new_episode = gazu.shot.new_episode(project_details, episode_name, client=client)
    print(f" ------ >>> New Episode '{new_episode['name']}' created successfully in {project_name}")
    return new_episode

### How to use : 
# connectKitsuServer(PCGI_Kitsu_details)

# PGB_episode = episode_get_by_name("PGB", "s00e000")
# print(f" ------ >>> Details of Episode S0Ep000 in Piggy Builders : {PGB_episode}")

# PGB_all_sequences_in_episode = episode_get_all_sequences("PGB", "s00e000")
# print(f" ------ >>> Number of sequences in episode S0Ep000 of Piggy Builders : {len(PGB_all_sequences_in_episode)}")

# PGB_create_new_episode = episode_create_new("PGB", "TESTEP000")

###
### ------------ >>> Sequence :
###

def sequence_get_by_name(project_name, episode_name, sequence_name, client=default_client):
    '''
    ### >>> Get details of Sequence by Name :
    ###     >>> Input : Name of Project (type : string)
    ###     >>> Input : Name of Episode (type : string)
    ###     >>> Input : Name of Sequence (type : string)
    '''
    project_details = project_details_get_by_name(project_name, client=client)
    episode_details = episode_get_by_name(project_name, episode_name, client=client)
    return gazu.shot.get_sequence_by_name(project_details, sequence_name, episode_details, client=client)

def sequence_get_by_shot_id(shot_id, client=default_client):
    '''
    ### >>> Get details of Sequence by Shot ID :
    ###     >>> Input : Shot ID
    '''
    return gazu.shot.get_sequence(shot_id, client=client)

def sequence_get_all_shots(project_name, episode_name, sequence_name, client=default_client):
    '''
    ### >>> Get details of all Shots in an Sequence :
    ###     >>> Input : Name of Project (type : string)
    ###     >>> Input : Name of Episode (type : string)
    ###     >>> Input : Name of Sequence (type : string)
    '''
    project_details = project_details_get_by_name(project_name, client=client)
    episode_details = episode_get_by_name(project_name, episode_name, client=client)
    sequence_details = sequence_get_by_name(project_name, episode_name, sequence_name, client=client)
    return gazu.shot.all_shots_for_sequence(sequence_details, client=client)

def sequence_create_new(project_name, episode_name, sequence_name, client=default_client):
    '''
    ### >>> Create new Sequence by Name :
    ###     >>> Input : Name of Project (type : string)
    ###     >>> Input : Name of Episode (type : string)
    '''
    project_details = project_details_get_by_name(project_name, client=client)
    episode_details = episode_get_by_name(project_name, episode_name, client=client)
    new_sequence = gazu.shot.new_sequence(project_details, sequence_name, episode_details, client=client)
    print(f" ------ >>> New Sequence '{new_sequence['name']}' created successfully in {project_name}_{episode_name}")
    return new_sequence

def movie_sequence_get_by_name(project_name, sequence_name, client=default_client):
    '''
    ### >>> Get details of Sequence by Name :
    ###     >>> Input : Name of Project (type : string)
    ###     >>> Input : Name of Sequence (type : string)
    '''
    project_details = project_details_get_by_name(project_name, client=client)
    return gazu.shot.get_sequence_by_name(project_details, sequence_name, client=client)

def movie_sequence_get_all_shots(project_name, sequence_name, client=default_client):
    '''
    ### >>> Get details of all Shots in an Sequence :
    ###     >>> Input : Name of Project (type : string)
    ###     >>> Input : Name of Sequence (type : string)
    '''
    project_details = project_details_get_by_name(project_name, client=client)
    sequence_details = movie_sequence_get_by_name(project_name, sequence_name, client=client)
    return gazu.shot.all_shots_for_sequence(sequence_details, client=client)

def movie_sequence_create_new(project_name, sequence_name, client=default_client):
    '''
    ### >>> Create new Sequence by Name :
    ###     >>> Input : Name of Project (type : string)
    '''
    project_details = project_details_get_by_name(project_name, client=client)
    new_sequence = gazu.shot.new_sequence(project_details, sequence_name, client=client)
    print(f" ------ >>> New Sequence '{new_sequence['name']}' created successfully in {project_name}")
    return new_sequence

### How to use : 
# connectKitsuServer(PCGI_Kitsu_details)

# PGB_sequence = sequence_get_by_name("PGB", "s00e000", "sq01")
# print(f" ------ >>> Details of s0ep000_sq01 in Piggy Builders : {PGB_sequence}")

# PGB_sequence_shots = sequence_get_all_shots("PGB", "s00e000", "sq01")
# print(f" ------ >>> Number of shots in S0Ep000_Sq01 of Piggy Builders : {len(PGB_sequence_shots)}")

# PGB_create_new_sequence = sequence_create_new("PGB", "s00e000", "sq02")

###
### ------------ >>> Shot :
###

def shot_get_by_shot_id(shot_id, client=default_client):
    '''
    ### >>> Get details of Shot by Shot ID :
    ###     >>> Input : Shot ID
    '''
    return gazu.shot.get_shot(shot_id, client=client)

def shot_get_by_name(project_name, episode_name, sequence_name, shot_name, client=default_client):
    '''
    ### >>> Get details of Shot by name :
    ###     >>> Input : Name of Project (type : string)
    ###     >>> Input : Name of Episode (type : string)
    ###     >>> Input : Name of Sequence (type : string)
    ###     >>> Input : Name of Shot (type : string)
    '''
    sequence_details = sequence_get_by_name(project_name, episode_name, sequence_name, client=client)
    return gazu.shot.get_shot_by_name(sequence_details, shot_name, client=client)

def shot_create_new(project_name, episode_name, sequence_name, shot_name, client=default_client):
    '''
    ### >>> Create new Shot by name :
    ###     >>> Input : Name of Project (type : string)
    ###     >>> Input : Name of Episode (type : string)
    ###     >>> Input : Name of Sequence (type : string)
    ###     >>> Input : Name of Shot (type : string)
    '''
    project_details = project_details_get_by_name(project_name, client=client)
    sequence_details = sequence_get_by_name(project_name, episode_name, sequence_name, client=client)
    new_shot = gazu.shot.new_shot(project_details, sequence_details, shot_name, client=client)
    print(f" ------ >>> New Shot '{new_shot['name']}' created successfully in {project_name}_{episode_name}_{sequence_name}")
    return new_shot

def movie_shot_get_by_name(project_name, sequence_name, shot_name, client=default_client):
    '''
    ### >>> Get details of Shot by name :
    ###     >>> Input : Name of Project (type : string)
    ###     >>> Input : Name of Sequence (type : string)
    ###     >>> Input : Name of Shot (type : string)
    '''
    sequence_details = movie_sequence_get_by_name(project_name, sequence_name, client=client)
    return gazu.shot.get_shot_by_name(sequence_details, shot_name, client=client)

def movie_shot_create_new(project_name, sequence_name, shot_name, client=default_client):
    '''
    ### >>> Create new Shot by name :
    ###     >>> Input : Name of Project (type : string)
    ###     >>> Input : Name of Sequence (type : string)
    ###     >>> Input : Name of Shot (type : string)
    '''
    project_details = project_details_get_by_name(project_name, client=client)
    sequence_details = movie_sequence_get_by_name(project_name, sequence_name, client=client)
    new_shot = gazu.shot.new_shot(project_details, sequence_details, shot_name, client=client)
    print(f" ------ >>> New Shot '{new_shot['name']}' created successfully in {project_name}_{sequence_name}")
    return new_shot

### How to use : 
connectKitsuServer(PCGI_Kitsu_details)

PGB_shot = shot_get_by_name("PGB", "s00e000", "sq01", "sh005")
print(f" ------ >>> Details of S0Ep000_Sq01_Sh005 in Piggy Builders : {PGB_shot}")
# print(f" ------ >>> Number of frames in Sq01_Sh005 in Piggy Builders : {PGB_shot['nb_frames']}")

# PGB_create_new_shot = shot_create_new("PGB", "s00e000", "sq02", "sh015")



###  -------------------------------------------------------------------------------------- ###


### ----------------- >>> Assets : 

def asset_type_details_get_all(client=default_client):
    '''
    ### >>> Get details of all Asset Types in the database
    '''
    return gazu.asset.all_asset_types(client=client)

def asset_type_details_get_by_name(asset_type_name, client=default_client):
    '''
    ### >>> Get Asset Type Details by name :
    ###     >>> Input : Asset Type name (type : string)
    '''
    return gazu.asset.get_asset_type_by_name(asset_type_name, client=client)

def asset_type_details_get_by_id(asset_type_id, client=default_client):
    '''
    ### >>> Get Asset Type Details by ID :
    ###     >>> Input : Asset Type ID (type : string)
    '''
    return gazu.asset.get_asset_type(asset_type_id, client=client)

def asset_details_get_by_id(asset_id, client=default_client):
    '''
    ### >>> Get Asset Details by ID :
    ###     >>> Input : Asset ID (type : string)
    '''
    return gazu.asset.get_asset(asset_id, client=client)

### How to use : 
# connectKitsuServer(PCGI_Kitsu_details)

# all_asset_types = asset_type_details_get_all()
# print(f" ------ >>> Number of Asset Types on Kitsu Server : {len(all_asset_types)}")

# asset_type_details = asset_type_details_get_by_name("Character")
# print(f" ------ >>> Details of Asset Type : {asset_type_details}")

###
### -------- >>> Assets in a project :
###

def project_get_all_asset_type(project_name, client=default_client):
    '''
    ### >>> Get details of all Asset Types used in a Project :
    ###     >>> Input : Name of Project (type : string)
    '''
    project_details = project_details_get_by_name(project_name, client=client)
    return gazu.asset.all_asset_types_for_project(project_details, client=client)

def project_get_all_assets(project_name, client=default_client):
    '''
    ### >>> Get details of all Assets used in a Project :
    ###     >>> Input : Name of Project (type : string)
    '''
    project_details = project_details_get_by_name(project_name, client=client)
    return gazu.asset.all_assets_for_project(project_details, client=client)

def project_get_asset_by_name(project_name, asset_name, client=default_client):
    '''
    ### >>> Get Asset Details by name :
    ###     >>> Input : Name of Project (type : string)
    ###     >>> Input : Name of Asset (type : string)
    '''
    project_details = project_details_get_by_name(project_name, client=client)
    return gazu.asset.get_asset_by_name(project_details, asset_name, client=client)

def project_get_assets_by_type(project_name, asset_type_name, client=default_client):
    '''
    ### >>> Get details of all Assets by name of Project and Asset Type :
    ###     >>> Input : Name of Project (type : string)
    ###     >>> Input : Name of Asset Type (type : string)
    '''
    project_details = project_details_get_by_name(project_name, client=client)
    asset_type_details = asset_type_details_get_by_name(asset_type_name, client=client)
    return gazu.asset.all_assets_for_project_and_type(project_details, asset_type_details, client=client)

def project_get_asset_type_by_asset_name(project_name, asset_name, client=default_client):
    '''
    ### >>> Get details of Asset Type by name Asset :
    ###     >>> Input : Name of Project (type : string)
    ###     >>> Input : Name of Asset (type : string)
    '''
    asset_details = project_get_asset_by_name(project_name, asset_name, client=client)
    asset_entity_id = asset_details['entity_type_id']
    return gazu.asset.get_asset_type(asset_entity_id, client=client)

def project_get_asset_id_by_asset_name(project_name, asset_name, client=default_client):
    '''
    ### >>> Get Asset ID by name of Asset :
    ###     >>> Input : Name of Project (type : string)
    ###     >>> Input : Name of Asset (type : string)
    '''
    asset_details = project_get_asset_by_name(project_name, asset_name, client=client)
    asset_id = asset_details['id']
    return asset_id

def project_create_new_asset(project_name, asset_type_name, asset_name, asset_description="", client=default_client):
    '''
    ### >>> Create a new asset :
    ###     >>> Input : Name of Project (type : string)
    ###     >>> Input : Name of Asset Type (type : string)
    ###     >>> Input : Name of Asset (type : string)
    ###     >>> Input : Description of Asset (type : string) [OPTIONAL]
    '''
    project_details = project_details_get_by_name(project_name, client=client)
    asset_type_details = asset_type_details_get_by_name(asset_type_name, client=client)
    new_asset = gazu.asset.new_asset(project_details, asset_type_details, asset_name, asset_description, client=client)
    print(f" ------ >>> New Asset '{new_asset['name']}' created successfully in {project_name}")
    return new_asset

def project_asset_remove(project_name, asset_name, client=default_client):
    '''
    ### >>> Remove Asset by name :
    ###     >>> Input : Name of Asset (type : string)
    '''
    asset_details = project_get_asset_by_name(project_name, asset_name, client=client)
    return gazu.asset.remove_asset(asset_details, client=client)


def project_update_asset(project_name, asset_details, client=default_client):
    '''
    ### >>> Update details of a Asset using details from another Asset :
    ###     >>> Input : Name of Project (type : string)
    ###     >>> Input : Details of Asset (type : dict)
    '''
    project_details = project_details_get_by_name(project_name, client=client)
    updated_asset_details = gazu.asset.update_asset(asset_details, client=client)
    print(f" ------ >>> Details of '{asset_details['name']}' updated successfully in {project_name}")
    return updated_asset_details

### How to use : 
# connectKitsuServer(PCGI_Kitsu_details)

# PGB_types_of_assets = project_get_all_asset_type("PGB")
# print(f" ------ >>> Number of Asset Types in Piggy Builders : {len(PGB_types_of_assets)}")

# PGB_list_of_assets = project_get_all_assets("PGB")
# print(f" ------ >>> Number of Assets in Piggy Builders : {len(PGB_list_of_assets)}")

# PGB_asset = project_get_asset_by_name("PGB", "day001")
# print(f" ------ >>> Get Details of Asset in Piggy Builders : {PGB_asset}")

# PGB_type_of_asset = project_get_asset_type_by_asset_name("PGB", "day001")
# print(f" ------ >>> Details of Asset Type of Asset day001 : {PGB_type_of_asset['name']}")

# PBG_list_asset_by_type = project_get_assets_by_type("PGB", "ambiance")
# print(f" ------ >>> Number of Character assets of PGB project : {len(PBG_list_asset_by_type)}")

# PGB_create_new_asset = project_create_new_asset("PGB", "Character", "A_Test", "This is a test character")
# print(f" ------ >>> Add a new test character asset to Piggy Builders : {PGB_create_new_asset}")

# PGB_remove_asset = project_asset_remove("PGB", "A_Test")
# print(f" ------ >>> Successfully removed test character asset from Piggy Builders")


###
### -------- >>> Assets in a shot :
###

def shot_get_all_asset_types(project_name, episode_name, client=default_client):
    '''
    ### >>> Get details of all Asset Types used in a Shot :
    ###     >>> Input : Name of Project (type : string)
    ###     >>> Input : Name of Episode (type : string)
    ###     >>> Input : Name of Sequence (type : string)
    ###     >>> Input : Name of Shot (type : string)
    '''
    shot_details = shot_get_by_name(project_name, episode_name, sequence_name, shot_name, client=client)
    return gazu.asset.all_asset_types_for_shot(shot_details, client=client)

def shot_get_assets(project_name, episode_name, sequence_name, shot_name, client=default_client):
    '''
    ### >>> Get details of all Assets used in a Shot :
    ###     >>> Input : Name of Project (type : string)
    ###     >>> Input : Name of Episode (type : string)
    ###     >>> Input : Name of Sequence (type : string)
    ###     >>> Input : Name of Shot (type : string)
    '''
    shot_details = shot_get_by_name(project_name, episode_name, sequence_name, shot_name, client=client)
    return gazu.asset.all_assets_for_shot(shot_details, client=client)

### How to use : 
# connectKitsuServer(PCGI_Kitsu_details)

# PGB_shot_types_of_assets = shot_get_all_asset_types("PGB", "s00e000", "sq01", "sh005")
# print(f" ------ >>> Number of Asset Types in Piggy Builders s00e000_sq01_sh005 : {len(PGB_shot_types_of_assets)}")

# PGB_shot_list_of_assets = shot_get_assets("PGB", "s00e000", "sq01", "sh010")
# print(f" ------ >>> Number of Assets in Piggy Builders s00e000_sq01_sh005 : {len(PGB_shot_list_of_assets)}")


###  -------------------------------------------------------------------------------------- ###


### ----------------- >>> Casting Breakdown :

def breakdown_get_shot_casting(project_name, episode_name, sequence_name, shot_name, client=default_client):
    '''
    ### >>> Get details of Casting in a Shot :
    ###     >>> Input : Name of Project (type : string)
    ###     >>> Input : Name of Episode (type : string)
    ###     >>> Input : Name of Sequence (type : string)
    ###     >>> Input : Name of Shot (type : string)
    '''
    shot_details = shot_get_by_name(project_name, episode_name, sequence_name, shot_name, client=client)
    casting_details = gazu.casting.get_shot_casting(shot_details, client=client)

    asset_list = {}
    for asset_details in casting_details:
        asset_name = asset_details['asset_name']
        asset_list[asset_name] = asset_details['nb_occurences']

    return casting_details, asset_list

def breakdown_update_shot_casting(project_name, episode_name, sequence_name, shot_name, shot_casting, client=default_client):
    '''
    ### >>> Update Casting of a Shot :
    ###     >>> Input : Name of Project (type : string)
    ###     >>> Input : Name of Episode (type : string)
    ###     >>> Input : Name of Sequence (type : string)
    ###     >>> Input : Name of Shot (type : string)
    ###     >>> Input : Shot Casting using breakdown_get_shot_casting (type : dict)

    ###     >>> Input : Casting Details (type : dict)
    ###             >>> Ex: `casting_details = [{"asset_id": "asset-1", "nb_occurences": 3}]`
    '''
    project_details = project_details_get_by_name(project_name, client=client)
    shot_details = shot_get_by_name(project_name, episode_name, sequence_name, shot_name, client=client)

    asset_list = []
    casting_details = []
    for asset_details in shot_casting:
        asset_name = asset_details['asset_name']
        asset_id = project_get_asset_id_by_asset_name(project_name, asset_name, client=client)
        asset_count = asset_details['nb_occurences']

        asset_list.append(asset_name)
        casting_details.append({"asset_id": asset_id, "nb_occurences": asset_count})

    update_casting = gazu.casting.update_shot_casting(project_details, shot_details, casting_details, client=client)
    print(f" ------ >>> Casting updated for shot {shot_name} : {asset_list}")
    return asset_list

### How to use : 
# connectKitsuServer(PCGI_Kitsu_details)

# PGB_casting_for_s00e000_sh005 = breakdown_get_shot_casting("PGB", "s00e000", "sq01", "sh005")
# print(f" ------ >>> Number of casting in Piggy Builders s00e000_sq01_sh005 : {len(PGB_casting_for_s00e000_sh005)}")

# PGB_add_casting_for_s00e000_sh010 = breakdown_add_shot_casting("PGB", "s00e000", "sq01", "sh010", PGB_casting_for_s00e000_sh005)

# PGB_update_casting_for_s00e000_sh010 = breakdown_update_shot_casting("PGB", "s00e000", "sq01", "sh010", PGB_casting_for_s00e000_sh005)

###  -------------------------------------------------------------------------------------- ###

###
### --------- >>> Retrieve all Task Types by name or ID: 
###

def task_get_all_types(client=default_client):
    ''' 
    ### >>> Get details of all Task Types in the database
    '''
    return gazu.task.all_task_types(client=client)

def task_type_get_by_id(task_type_id, client=default_client):
    '''
    ### >>> Get details of Task Type by Task Type ID :
    ###     >>> Input : Task Type ID (type : string)
    '''
    return gazu.task.get_task_type(task_type_id, client=client)

def task_type_get_by_name(task_type_name, client=default_client):
    '''
    ### >>> Get details of Task Type by name :
    ###     >>> Input : Name of Task Type (type : string)
    '''
    return gazu.task.get_task_type_by_name(task_type_name, client=client)

### How to use : 
# connectKitsuServer(PCGI_Kitsu_details)

# details_of_all_task_types = task_get_all_types()
# print(f" ------ >>> Number of Task Types in Kitsu server : {len(details_of_all_task_types)}")

# task_types_details_ny_name = task_type_get_by_name("lay")
# print(f" ------ >>> Layout task details : {task_types_details_ny_name}")

###
### --------- >>> Retrieve all Task Types for shot or sequence: 
###

def task_get_all_types_for_asset(project_name, asset_name, client=default_client):
    ''' 
    ### >>> Get details of all Task Types for Asset : 
    ###     >>> Input : Name of Project (type : string)
    ###     >>> Input : Name of Asset (type : string)
    '''
    asset_details = project_get_asset_by_name(project_name, asset_name, client=client)
    return gazu.task.all_task_types_for_asset(asset_details, client=client)

def task_get_all_types_for_sequence(project_name, episode_name, sequence_name, client=default_client):
    ''' 
    ### >>> Get details of all Task Types for Sequence : 
    ###     >>> Input : Name of Project (type : string)
    ###     >>> Input : Name of Episode (type : string)
    ###     >>> Input : Name of Sequence (type : string)
    '''
    sequence_details = sequence_get_by_name(project_name, episode_name, sequence_name, client=client)
    return gazu.task.all_task_types_for_sequence(sequence_details, client=client)

def task_get_all_types_for_shot(project_name, episode_name, sequence_name, shot_name, client=default_client):
    ''' 
    ### >>> Get details of all Task Types for Shot : 
    ###     >>> Input : Name of Project (type : string)
    ###     >>> Input : Name of Episode (type : string)
    ###     >>> Input : Name of Sequence (type : string)
    ###     >>> Input : Name of Shot (type : string)
    '''
    shot_details = shot_get_by_name(project_name, episode_name, sequence_name, shot_name, client=client)
    return gazu.task.all_task_types_for_shot(shot_details, client=client)

### How to use : 
# connectKitsuServer(PCGI_Kitsu_details)

# PGB_asset_task_types = task_get_all_types_for_asset("BBL", "Iceman")
# print(f" ------ >>> Number of task types for Iceman : {len(PGB_asset_task_types)}")

# PGB_sequence_task_types = task_get_all_types_for_sequence("PGB", "s00ep000", "sq01")
# print(f" ------ >>> Number of task types for PGB_s00e000_sq01 : {len(PGB_sequence_task_types)}")

# PGB_shot_task_types = task_get_all_types_for_shot("PGB", "s00ep000", "sq01", "sh005")
# print(f" ------ >>> Number of task types for PGB_s00e000_sq01_sh005 : {len(PGB_shot_task_types)}")


###
### --------- >>> Retrieve all Task details for a given asset, shot, or sequence:
###

def asset_get_task_by_name(project_name, asset_name, task_type_name, client=default_client):
    '''
    ### >>> Get details of Task for Asset :
    ###     >>> Input : Name of Project (type : string)
    ###     >>> Input : Name of Asset (type : string)
    ###     >>> Input : Name of Task Type (type : string)
    '''
    asset_details = project_get_asset_by_name(project_name, asset_name, client=client)
    task_type_details = task_type_get_by_name(task_type_name, client=client)
    return gazu.task.get_task_by_name(asset_details, task_type_details, client=client)
    
def asset_get_task_list(project_name, asset_name, client=default_client):
    '''
    ### >>> Get details of all Tasks Types for Asset :
    ###     >>> Input : Name of Project (type : string)
    ###     >>> Input : Name of Asset (type : string)
    '''
    asset_details = project_get_asset_by_name(project_name, asset_name, client=client)
    return gazu.task.all_tasks_for_asset(asset_details, client=client)

def sequence_get_task_list(project_name, episode_name, sequence_name, client=default_client):
    '''
    ### >>> Get details of all Tasks for Sequence :
    ###     >>> Input : Name of Project (type : string)
    ###     >>> Input : Name of Episode (type : string)
    ###     >>> Input : Name of Sequence (type : string)
    '''
    sequence_details = sequence_get_by_name(project_name, episode_name, sequence_name, client=client)
    return gazu.task.all_tasks_for_sequence(sequence_details, client=client)

def shot_get_task_list(project_name, episode_name, sequence_name, shot_name, client=default_client):
    '''
    ### >>> Get details of all Tasks for Shot :
    ###     >>> Input : Name of Project (type : string)
    ###     >>> Input : Name of Episode (type : string)
    ###     >>> Input : Name of Sequence (type : string)
    ###     >>> Input : Name of Shot (type : string)
    '''
    shot_details = shot_get_by_name(project_name, episode_name, sequence_name, shot_name, client=client)
    return gazu.task.all_tasks_for_shot(shot_details, client=client)

def shot_get_task_by_name(project_name, episode_name, sequence_name, shot_name, task_type_name, client=default_client):
    '''
    ### >>> Get details of Tasks for Shot by Task Type :
    ###     >>> Input : Name of Project (type : string)
    ###     >>> Input : Name of Episode (type : string)
    ###     >>> Input : Name of Sequence (type : string)
    ###     >>> Input : Name of Shot (type : string)
    ###     >>> Input : Name of Task Type (type : string)
    '''
    shot_details = shot_get_by_name(project_name, episode_name, sequence_name, shot_name, client=client)
    task_type_details = task_type_get_by_name(task_type_name, client=client)
    return gazu.task.get_task_by_name(shot_details, task_type_details, client=client)

def movie_shot_get_task_by_name(project_name, sequence_name, shot_name, task_type_name, client=default_client):
    '''
    ### >>> Get details of Tasks for Shot by Task Type :
    ###     >>> Input : Name of Project (type : string)
    ###     >>> Input : Name of Sequence (type : string)
    ###     >>> Input : Name of Shot (type : string)
    ###     >>> Input : Name of Task Type (type : string)
    '''
    shot_details = movie_shot_get_by_name(project_name, sequence_name, shot_name, client=client)
    task_type_details = task_type_get_by_name(task_type_name, client=client)
    return gazu.task.get_task_by_name(shot_details, task_type_details, client=client)

### How to use : 
# connectKitsuServer(PCGI_Kitsu_details)

# list_of_asset_task_types = asset_get_task_list("PGB", "brian001")
# print(f" ------ >>> Number of Task Types for brian001 : {len(list_of_asset_task_types)}")

# asset_task_details = asset_get_task_by_name("PGB", "brian001", "mod")
# print(f" ------ >>> Modelling Task details for brian001 : {asset_task_details}")

# sequence_task_list = sequence_get_task_list("PGB", "s00e000", "sq01")
# print(f" ------ >>> Number of Tasks for PGB_S0Ep000_Sq01 : {len(sequence_task_list)}")

# shot_task_list = shot_get_task_list("PGB", "s00e000", "sq01", "sh005")
# print(f" ------ >>> Number of Tasks for PGB_S0Ep000_Sq01_sh005 : {len(shot_task_list)}")

# shot_task_by_task_type = shot_get_task_by_name("PGB", "s00e000", "sq01", "sh005", "lay")
# print(f" ------ >>> Details of Layout Task for PGB_S0Ep000_Sq01_sh005 : {shot_task_by_task_type}")


###
### --------- >>> Retrieve Task Status:
###

def task_status_get_by_id(task_status_id, client=default_client):
    '''
    ### >>> Get details of Task Status by Task Status ID :
    ###     >>> Input : Task Status ID
    '''
    return gazu.task.get_task_status(task_status_id, client=client)

def task_status_get_by_name(task_status_name, client=default_client):
    '''
    ### >>> Get details of  Task Status by name :
    ###     >>> Input : Name of Task Status (type : string)
    '''
    return gazu.task.get_task_status_by_name(task_status_name, client=client)

def task_status_get_by_short_name(task_status_short_name, client=default_client):
    '''
    ### >>> Get details of Task Status by short name :
    ###     >>> Input : Short Name of Task Status (type : string)
    '''
    task_status_details = gazu.task.get_task_status_by_short_name(task_status_short_name, client=client)

    if task_status_details is None:
        task_status_short_name_cap = task_status_short_name.upper()
        task_status_details = gazu.task.get_task_status_by_short_name(task_status_short_name_cap, client=client)

    if task_status_details is None:
        task_status_short_name_lower = task_status_short_name.lower()
        task_status_details = gazu.task.get_task_status_by_short_name(task_status_short_name_lower, client=client)

    if task_status_details is None:
        task_status_short_name_lower = task_status_short_name.capitalize()
        task_status_details = gazu.task.get_task_status_by_short_name(task_status_short_name_lower, client=client)

    if task_status_details is None:
        print(f" ------ >>> Error : Task Status not found ! ")

    return task_status_details

def task_status_create_new(task_status_name, task_status_short_name, task_status_color, client=default_client):
    '''
    ### >>> Create a new Task Status :
    ###     >>> Input : Name of Task Status (type : string)
    ###     >>> Input : Short name of Task Status (type : string)
    ###     >>> Input : Color of Task Status (type : string : #00FF00)
    '''
    new_task_status = gazu.task.new_task_status(task_status_name, task_status_short_name, task_status_color, client=client)
    print(f" ------ >>> New Task Status {task_status_short_name} created successfully !")
    return new_task_status

def task_status_remove(task_status_short_name, client=default_client):
    '''
    ### >>> Remove Task Status from database :
    ###     >>> Input : Short Name of Task Status (type : string)
    '''
    task_status_details = task_status_get_by_short_name(task_status_short_name, client=client)
    remove_task_status = gazu.task.remove_task_status(task_status_details, client=client)
    print(f" ------ >>> Task Status {task_status_short_name} removed successfully !")
    return remove_task_status

### How to use : 
# connectKitsuServer(PCGI_Kitsu_details)

# shot_task_by_task_type = shot_get_task_by_name("PGB", "s00e000", "sq01", "sh005", "lay")
# task_status_by_id = task_status_get_by_id(shot_task_by_task_type['task_status_id'])
# print(f" ------ >>> Task Status of Layout Task for PGB_S0Ep000_Sq01_sh005  : {task_status_by_id['short_name']}")

# task_status_by_name = task_status_get_by_name('Director Approved')
# print(f" ------ >>> Details of Task status  : {task_status_by_name}")

# task_status_by_short_name = task_status_get_by_short_name('nys')
# print(f" ------ >>> Details of Task Status : {task_status_by_short_name}")


###### -------!!! TO DO : Convert following for our use !!!-------

    # Retrieve all Tasks for a given asset, shot, or sequence:
    # tasks = gazu.task.all_tasks_for_entity_and_task_type(entity_dict, task_type)
    # tasks = gazu.task.all_tasks_for_task_status(
    #     project_dict, 
    #     task_type_dict,
    #     task_status_dict
    # )

    # Set a given task status as work in progress:
    # gazu.task.start_task(task_dict)

    # Create a new task for a given asset:
    # task = gazu.task.new_task(asset, task_type)
    # task = gazu.task.new_task(asset, task_type, task_status=wip)
    # task = gazu.task.new_task(asset, task_type, assignees=[person_dict])


###  -------------------------------------------------------------------------------------- ###

###
### --------- >>> Comments: 
###

def add_task_comment(task_details, task_status_name, artist="", comment="", checklist=[], attachments=[], client=default_client):
    '''
    ### >>> Add Comment for Task :
    ###     >>> Input : Details of Task details using asset_get_task_by_name() or shot_get_task_by_name()
    ###     >>> Input : Name of Task Status
    ###     >>> Input : Name or Email ID of Artist [OPTIONAL]
    ###     >>> Input : Comment (type : string) [OPTIONAL]
    '''
    if artist !="":
        if "@" in artist:
            artist_details = team_member_get_by_email(artist, client=client)
        else:
            artist_details = team_member_get_by_name(artist, client=client)
    else:
        artist_details = team_member_get_by_email("shiva.bot@philmcgi.com", client=client)

    task_status_details = task_status_get_by_short_name(task_status_name, client=client)
    new_comment = gazu.task.add_comment(task_details, task_status_details, comment=comment, person=artist_details, checklist=checklist, attachments=attachments, client=client)
    print(f" ------ >>> New Comment added by {artist_details['full_name']}, Status set to {task_status_name}")
    return new_comment

def asset_get_latest_task_comment(project_name, asset_name, task_type_name, client=default_client):
    '''
    ### >>> Get comments for a given shot task :
    ###     >>> Input : Name of Project (type : string)
    ###     >>> Input : Name of Asset (type : string)
    ###     >>> Input : Name of Task Type (type : string)
    '''
    asset_task_details = asset_get_task_by_name(project_name, asset_name, task_type_name, client=client)
    asset_task_id = asset_task_details['id']
    asset_task_comment_latest = gazu.task.get_last_comment_for_task(asset_task_id, client=client)
    return asset_task_comment_latest

def asset_get_all_task_comment(project_name, asset_name, task_type_name, client=default_client):
    '''
    ### >>> Get comments for a given shot task :
    ###     >>> Input : Name of Project (type : string)
    ###     >>> Input : Name of Asset (type : string)
    ###     >>> Input : Name of Task Type (type : string)
    '''
    asset_task_details = asset_get_task_by_name(project_name, asset_name, task_type_name, client=client)
    asset_task_id = asset_task_details['id']
    asset_task_comment_all = gazu.task.all_comments_for_task(asset_task_id, client=client)
    return asset_task_comment_all

def shot_get_latest_task_comment(project_name, episode_name, sequence_name, shot_name, task_type_name, client=default_client):
    '''
    ### >>> Get comments for a given shot task :
    ###     >>> Input : Name of Project (type : string)
    ###     >>> Input : Name of Episode (type : string)
    ###     >>> Input : Name of Sequence (type : string)
    ###     >>> Input : Name of Shot (type : string)
    ###     >>> Input : Name of Task Type (type : string)
    '''
    shot_task_details = shot_get_task_by_name(project_name, episode_name, sequence_name, shot_name, task_type_name, client=client)
    shot_task_id = shot_task_details['id']
    shot_task_comments_latest = gazu.task.get_last_comment_for_task(shot_task_id, client=client)
    return shot_task_comments_latest

def movie_shot_get_latest_task_comment(project_name, sequence_name, shot_name, task_type_name, client=default_client):
    '''
    ### >>> Get comments for a given shot task :
    ###     >>> Input : Name of Project (type : string)
    ###     >>> Input : Name of Sequence (type : string)
    ###     >>> Input : Name of Shot (type : string)
    ###     >>> Input : Name of Task Type (type : string)
    '''
    shot_task_details = movie_shot_get_task_by_name(project_name, sequence_name, shot_name, task_type_name, client=client)
    shot_task_id = shot_task_details['id']
    shot_task_comments_latest = gazu.task.get_last_comment_for_task(shot_task_id, client=client)
    return shot_task_comments_latest

def shot_get_all_task_comment(project_name, episode_name, sequence_name, shot_name, task_type_name, client=default_client):
    '''
    ### >>> Get all comments for a given shot task :
    ###     >>> Input : Name of Project (type : string)
    ###     >>> Input : Name of Episode (type : string)
    ###     >>> Input : Name of Sequence (type : string)
    ###     >>> Input : Name of Shot (type : string)
    ###     >>> Input : Name of Task Type (type : string)
    '''
    shot_task_details = shot_get_task_by_name(project_name, episode_name, sequence_name, shot_name, task_type_name, client=client)
    shot_task_id = shot_task_details['id']
    shot_task_comments_all = gazu.task.all_comments_for_task(shot_task_id, client=client)
    return shot_task_comments_all

def remove_task_comment(comment_details, client=default_client):
    '''
    ### >>> Remove comment for a given task :
    ###     >>> Input : Comment details using shot_get_task_comment or asset_get_task_comment
    '''
    remove_comment = gazu.task.remove_comment(comment_details, client=client)
    print(f" ------ >>> Comment removed successfully")
    return remove_comment

def shot_task_assign_artist(project_name, episode_name, sequence_name, shot_name, task_type_name, artist="", client=default_client):
    '''
    ### >>> Assign a new artist to shot_task :
    ### >>> (use artist=None to remove all assigned artists)
    ###     >>> Input : Name of Project (type : string)
    ###     >>> Input : Name of Episode (type : string)
    ###     >>> Input : Name of Sequence (type : string)
    ###     >>> Input : Name of Shot (type : string)
    ###     >>> Input : Name of Task Type (type : string)
    ###     >>> Input : Name or Email ID of Artist [OPTIONAL]
    '''
    if artist !="":
        if "@" in artist:
            artist_details = team_member_get_by_email(artist, client=client)
        else:
            artist_details = team_member_get_by_name(artist, client=client)
    else:
        artist_details = None

    report_message = ""
    shot_task_details = shot_get_task_by_name(project_name, episode_name, sequence_name, shot_name, task_type_name, client=client)

    if artist_details is None and artist == "":
        gazu.task.clear_assignations(shot_task_details, person=None, client=client)
        report_message = f" ------ >>> Assigned artists for {shot_name}_{task_type_name} clear successfully !"
    if artist_details is None and artist != "":
        report_message = f" ------ >>> ERROR : Details for {artist} not found !"
    else:
        gazu.task.assign_task(shot_task_details, person=artist_details, client=client)
        report_message = f" ------ >>> Shot Task {shot_name}_{task_type_name} assigned to {artist_details['full_name']} successfully !"
        
    return report_message

def movie_shot_get_latest_task_comment(project_name, sequence_name, shot_name, task_type_name, client=default_client):
    '''
    ### >>> Get comments for a given shot task :
    ###     >>> Input : Name of Project (type : string)
    ###     >>> Input : Name of Sequence (type : string)
    ###     >>> Input : Name of Shot (type : string)
    ###     >>> Input : Name of Task Type (type : string)
    '''
    shot_task_details = movie_shot_get_task_by_name(project_name, sequence_name, shot_name, task_type_name, client=client)
    shot_task_id = shot_task_details['id']
    shot_task_comments_latest = gazu.task.get_last_comment_for_task(shot_task_id, client=client)
    return shot_task_comments_latest

### How to use : 
# connectKitsuServer(PCGI_Kitsu_details)

# shot_task = shot_get_task_by_name("PGB", "e000", "sq01", "sh005", "lay_preview")
# artist = "aditya.h@philmcgi.in"
# comment = "Artist opened file"
# add_new_comment = add_task_comment(shot_task, "WIP", artist, comment)

# asset_task_comment_latest = asset_get_latest_task_comment("PGB", "brian001", "mod")
# print(f" ------ >>> Task comments for Brian001 : {asset_task_comment_latest['text']}")

# asset_task_comment_all = asset_get_all_task_comment("PGB", "brian001", "mod")
# for task_comment in asset_task_comment_all:
#     task_comment_text = task_comment['text']
#     if task_comment_text == "" :
#         task_comment_text = "---no comments---"
#     print(f" ------ >>> Task comment for Brian001 : {task_comment_text}, Updated at {task_comment['updated_at']}")

# shot_task_latest_comment = shot_get_latest_task_comment("PGB", "s00e000", "sq01", "sh010", "lay")
# shot_task_latest_comment_text = shot_task_latest_comment['text']
# shot_task_latest_status = shot_task_latest_comment['task_status']['short_name']
# print(f" ------ >>> Task comment for Sh010 : {shot_task_latest_comment_text}, {shot_task_latest_status}")

# shot_task_comment_all = shot_get_all_task_comment("PGB", "s00e000", "sq01", "sh010", "lay")
# for task_comment in shot_task_comment_all:
#     task_comment_text = task_comment['text']
#     if task_comment_text == "" :
#         task_comment_text = "---no comments---"
#     print(f" ------ >>> Task comment for Sh010 : {task_comment_text}, Updated at {task_comment['updated_at']}")

# shot_task_comment_latest = shot_get_latest_task_comment("PGB", "s00e000", "sq01", "sh010", "lay")
# remove_latest_comment = remove_task_comment(shot_task_comment_latest)

# shot_task_assign_artist("PGB", "e000", "sq01", "sh005", "lay_preview", "aditya.h@philmcgi.in")

###  -------------------------------------------------------------------------------------- ###


### ------------ >>> Preview Files :

def add_shot_task_preview(project_name, episode_name, sequence_name, shot_name, task_type_name, preview_file_path, set_thumbnail=True, client=default_client):
    '''
    ### >>> Add a Preview Video File to the selected task :
    ###     >>> Input : Name of Project (type : string)
    ###     >>> Input : Name of Episode (type : string)
    ###     >>> Input : Name of Sequence (type : string)
    ###     >>> Input : Name of Shot (type : string)
    ###     >>> Input : Name of Task Type (type : string)
    ###     >>> Input : Name of Task Status (type : string)
    ###     >>> Input : Path of the Preview Video File
    '''
    shot_task_details = shot_get_task_by_name(project_name, episode_name, sequence_name, shot_name, task_type_name, client=client)
    latest_comment_details = shot_get_latest_task_comment(project_name, episode_name, sequence_name, shot_name, task_type_name, client=client)
    upload_preview_file = gazu.task.add_preview(shot_task_details, latest_comment_details, preview_file_path, client=client)
    if set_thumbnail is True:
        set_as_main = gazu.task.set_main_preview(upload_preview_file)
    print(f" ------ >>> Preview file uploaded successfully")
    return latest_comment_details

def movie_add_shot_task_preview(project_name, sequence_name, shot_name, task_type_name, preview_file_path, set_thumbnail=True, client=default_client):
    '''
    ### >>> Add a Preview Video File to the selected task :
    ###     >>> Input : Name of Project (type : string)
    ###     >>> Input : Name of Sequence (type : string)
    ###     >>> Input : Name of Shot (type : string)
    ###     >>> Input : Name of Task Type (type : string)
    ###     >>> Input : Name of Task Status (type : string)
    ###     >>> Input : Path of the Preview Video File
    '''
    shot_task_details = movie_shot_get_task_by_name(project_name, sequence_name, shot_name, task_type_name, client=client)
    latest_comment_details = movie_shot_get_latest_task_comment(project_name, sequence_name, shot_name, task_type_name, client=client)
    upload_preview_file = gazu.task.add_preview(shot_task_details, latest_comment_details, preview_file_path, client=client)
    if set_thumbnail is True:
        set_as_main = gazu.task.set_main_preview(upload_preview_file)
    print(f" ------ >>> Preview file uploaded successfully")
    return latest_comment_details

def download_task_preview(project_name, episode_name, sequence_name, shot_name, task_type_name, download_folder, client=default_client):
    '''
    ### >>> Download the Preview File :
    ###     >>> Input : Project (type : string)
    ###     >>> Input : Name of Episode (type : string)
    ###     >>> Input : Name of Sequence (type : string)
    ###     >>> Input : Name of Shot (type : string)
    ###     >>> Input : Download Folder (trype : string)
    '''
    shot_details = shot_get_by_name(project_name, episode_name, sequence_name, shot_name, client=client)
    preview_file_id = shot_details['preview_file_id']
    if preview_file_id is not None:
        preview_file_id = preview_file_id
        preview_file_name = f"{task_type_name}_{project_name}_{episode_name}_{sequence_name}_{shot_name}"
        preview_file = gazu.files.get_preview_file(preview_file_id, client=client)
        preview_file_extension = preview_file['extension']
        download_path = f"{download_folder}/{preview_file_name}.{preview_file_extension}"
        gazu.files.download_preview_file(preview_file_id, download_path, client=client)
        print(f" ------ >>> File downloaded successfully to {download_path}")
    else:
        preview_file_id = "No file found"
    return download_path

def movie_download_task_preview(project_name, sequence_name, shot_name, task_type_name, download_folder, client=default_client):
    '''
    ### >>> Download the Preview File :
    ###     >>> Input : Project (type : string)
    ###     >>> Input : Name of Episode (type : string)
    ###     >>> Input : Name of Sequence (type : string)
    ###     >>> Input : Name of Shot (type : string)
    ###     >>> Input : Download Folder (trype : string)
    '''
    shot_details = movie_shot_get_by_name(project_name, sequence_name, shot_name, client=client)
    preview_file_id = shot_details['preview_file_id']
    download_path = ""
    if preview_file_id is not None:
        preview_file_id = preview_file_id
        preview_file_name = f"{task_type_name}_{project_name}_{sequence_name}_{shot_name}"
        preview_file = gazu.files.get_preview_file(preview_file_id, client=client)
        preview_file_extension = preview_file['extension']
        download_path = f"{download_folder}/{preview_file_name}.{preview_file_extension}"
        gazu.files.download_preview_file(preview_file_id, download_path, client=client)
        print(f" ------ >>> File downloaded successfully to {download_path}")
    else:
        preview_file_id = "No file found"
    return download_path

def task_preview_get_latest(project_name, episode_name, sequence_name, shot_name, task_type_name, client=default_client):
    '''
    ### >>> Get ID of latest task preview file :
    ###     >>> Input : Project (type : string)
    ###     >>> Input : Name of Episode (type : string)
    ###     >>> Input : Name of Sequence (type : string)
    ###     >>> Input : Name of Shot (type : string)
    ###     >>> Input : Name of Task Type (type : string)
    '''
    shot_task_details = shot_get_task_by_name(project_name, episode_name, sequence_name, shot_name, task_type_name, client=client)
    all_preview_files = gazu.files.get_all_preview_files_for_task(shot_task_details)
    preview_file_latest_version = 0
    preview_file_latest_version_id = ""
    for preview_file in all_preview_files:
        preview_file_version = preview_file['revision']
        if preview_file_version > preview_file_latest_version:
            preview_file_latest_version = preview_file_version
            preview_file_latest_version_id = preview_file['id']
    print(f" ------ >>> Preview File Latest : version {preview_file_latest_version}, ID : {preview_file_latest_version_id}")
    return preview_file_latest_version_id

def task_preview_set_thumbnail(preview_file_id, client=default_client):
    '''
    ### >>> Set thumbnail for shot from Preview File :
    ###     >>> Input : ID of Preview file (type : string)
    '''
    gazu.task.set_main_preview(preview_file_id, client=client)
    report_message = f"Thumbnail updated successfully !"

    return report_message

### How to use : 
# connectKitsuServer(PCGI_Kitsu_details)
# preview_path = r"T:\productions\PB_Serie\episodes\s00e000_testphilmcgi\push\animatic_shots\s01e005_pieparty_sq01sh029.mov"

# task_type_name = "animatic2d"
# shot_task = shot_get_task_by_name("PGB", "s00e000", "sq01", "sh029", task_type_name)
# comment = "Animatics shared by Client"
# add_new_comment = add_task_comment(shot_task, "ok_dir", comment=comment)
# pgb_add_preview = add_shot_task_preview("PGB", "s00e000", "sq01", "sh029", task_type_name, preview_path)

# download_folder = f"D:\\Aditya_H\\tests\\24-07-19 - kitsu gazu test\\downloads"
# pgb_download_preview = download_task_preview("PGB", "s00e000", "sq01", "sh010", "animatic2d", download_folder)

# PGB_latest_preview_id = task_preview_get_latest("PGB", "e000", "sq01", "sh171", "lay_preview")
# task_preview_set_thumbnail(PGB_latest_preview_id)

###### -------!!! TO DO : Convert following for our use !!!-------

    # Change file tree template for given project:

    # gazu.files.set_project_file_tree(project_id, file_tree_template_name)
    # gazu.files.update_project_file_tree(project_id, {
    #   "working": {
    #     "mountpoint": "/working_files",
    #     "root": "productions",
    #     "folder_path": {
    #       "shot": "<Project>/shots/<Sequence>/<Shot>/<TaskType>",
    #       "asset": "<Project>/assets/<AssetType>/<Asset>/<TaskType>",
    #       "sequence": "<Project>/sequences/<Sequence>>/<TaskType>",
    #       "style": "lowercase"
    #     },
    #     "file_name": {
    #       "shot": "<Project>_<Sequence>_<Shot>_<TaskType>",
    #       "asset": "<Project>_<AssetType>_<Asset>_<TaskType>",
    #       "sequence": "<Project>_<Sequence>_<TaskType>",
    #       "style": "lowercase"
    #     }
    #   }
    # })

    # Get all output types:
    # output_types = gazu.files.all_output_types()

    # Retrieve given output type:
    # output_type = gazu.files.get_output_type(output_type_id)
    # output_type = gazu.files.get_output_type_by_name("Cache")
    # output_types = gazu.files.all_output_types_for_entity(asset_dict)
    # output_types = gazu.files.all_output_types_for_entity(shot_dict)
    # output_types = gazu.files.all_output_types_for_asset_instance(asset_dict)

    # Create a new output file:
    # output_type = gazu.files.new_output_type("Geometry", "geo")

    # Get all software:
    # softwares = gazu.files.all_softwares()

    # Retrieve given software:
    # software = gazu.files.get_software(software_id)
    # software = gazu.files.get_software_by_name("Maya")

    # Retrieve the given output file:
    # output_file = gazu.files.get_output_file(output_file_id)
    # output_file = gazu.files.get_output_file_by_path(path)

    # Retrieve output files related to given entity:
    # output_files = gazu.files.all_output_files_for_entity(
    #     asset_dict, output_type_dict, representation="abc")
    # output_files = gazu.files.all_output_files_for_asset_instance(
    #     asset_dict, output_type_dict, representation="abc")
    # output_files_dict = gazu.files.get_last_output_files_for_entity(asset_dict)
    # output_files_dict = gazu.files.get_last_output_files_for_entity(shot_dict)
    # output_files_dict = gazu.files.get_last_output_files_for_asset_instance(
    #     asset_instance_dict)

    # Manage output file revisions:
    # next_revision = gazu.files.get_next_entity_ouput_revision(task, output_type)
    # last_revision = gazu.files.get_last_entity_ouput_revision(task, output_type)
    # next_revision = gazu.files.get_next_asset_instance_ouput_revision(
    #     task, output_type)
    # last_revision = gazu.files.get_last_asset_instance_ouput_revision(
    #     task, output_type)

    # Create a new output file:
    # output_file = gazu.files.new_entity_output_file(
    #     asset_dict, # or shot_dict
    #     output_type_dict,
    #     task_type_dict,
    #     source_working_file_dict,
    #     "comment",
    #     person=person_dict, # author
    #     revision=1,
    #     nb_elements=1, # change it only for image sequences
    #     representation="ob",
    #     sep="/"
    # )

    # output_file = gazu.files.new_asset_instance_output_file(
    #     asset_instance_dict,
    #     output_type_dict,
    #     task_type_dict,
    #     source_working_file_dict,
    #     "comment",
    #     person=person_dict, # author
    #     revision=1,
    #     nb_elements=1, # change it only for image sequences
    #     representation="ob",
    #     sep="/"
    # )

    # Get working files:
    # working_files = gazu.files.get_working_files_for_task(task)
    # working_files = gazu.files.get_last_working_files(task)

    # Get a given working file:
    # working_file = gazu.files.get_working_file(working_id)

    # Get working files revision:
    # working_file = gazu.files.get_last_working_file_revision(
    #     task_dict, 
    #     name="main"
    # )

    # Create a new working file:
    # working_file = gazu.files.new_working_file(
    #     task_dict,
    #     name="main",
    #     software=software_dict,
    #     comment="",
    #     person=person_dict, # Automatically set as current user if set to None
    #     scene=1,
    #     revision=0, # If revision == 0, it is set as latest revision + 1
    #     sep="/"
    # )

    # Generate working file path from a given task:
    # file_path = gazu.files.build_working_file_path(
    #     task_dict, 
    #     name="main",
    #     mode="output", 
    #     software=software_dict,
    #     revision=1,
    #     sep="/"
    # )

    # Generate output file path from a given entity:
    # file_path = gazu.files.build_entity_output_file_path(
    #     entity_dict,
    #     output_type_dict,
    #     task_type_dict,
    #     name="main",
    #     mode="output",
    #     revision=1
    # )

    # Generate output file path from a given asset instance:
    # file_path = gazu.files.build_asset_instance_output_file_path(
    #     asset_instance_dict,
    #     temporal_entity_dict,
    #     output_type_dict,
    #     task_type_dict,
    #     name="main",
    #     mode="output",
    #     revision=1
    # )

    # Download files related to a preview:
    # gazu.files.download_preview_file(preview_file, "./target.mp4")
    # gazu.files.download_preview_file_thumbnail(preview_file, "./target.png")

###  -------------------------------------------------------------------------------------- ###


### ------------ >>> User Settings :

###### -------!!! TO DO : Convert following for our use !!!-------

    # def user_get_all_open_projects():
    #     ''' >>  Get a list of all open projects for current user : '''
    #     return gazu.user.all_open_projects()

    # projects = gazu.user.all_open_projects()

    # Assets and asset types:
    # asset_types = gazu.user.all_asset_types_for_project(project_dict)
    # assets = gazu.user.all_assets_for_asset_type_project(
    #     project_dict,
    #     asset_type_dict
    # )

    # Sequences and shots:
    # sequences = gazu.user.all_sequences_for_project(project_dict)
    # shots = gazu.user.all_shots_for_sequence(shot_dict)
    # scenes = gazu.user.all_scenes_for_sequence(shot_dict)

    # Tasks:
    # tasks = gazu.user.all_tasks_for_shot(shot_dict)
    # tasks = gazu.user.all_tasks_for_asset(asset_dict)
    # task_types = gazu.user.all_task_types_for_asset(asset_dict)
    # task_types = gazu.user.all_task_types_for_shot(shot_dict)