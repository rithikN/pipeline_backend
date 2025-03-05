
from rest_framework import serializers

from userauth.serializers import ArtistInfoSerializer

from .models import Project, Episode, Sequence, Shot, ReferenceFile


class ProjectSerializer(serializers.ModelSerializer):
    class Meta:
        model = Project
        fields = ['name', 'slug', 'code', 'descsription', 'start_date', 'end_date']

    def validate_code(self, value):
        """Ensure the project code is unique and follows naming conventions."""
        if not value.isupper():
            raise serializers.ValidationError("Project code must be in uppercase.")
        return value

    def validate(self, data):
        """Ensure the end date is after the start date."""
        if data.get('end_date') and data.get('start_date') and data['end_date'] < data['start_date']:
            raise serializers.ValidationError("End date cannot be earlier than start date.")
        return data



class EpisodeSerializer(serializers.ModelSerializer):
    class Meta:
        model = Episode
        fields = ['slug', 'name', 'project', 'description', 'start_date', 'end_date']

    def validate(self, data):
        """Ensure the episode dates fall within the project timeline."""
        project = data['project']
        if data.get('start_date') and data.get('end_date'):
            if project.start_date and data['start_date'] < project.start_date:
                raise serializers.ValidationError("Episode start date cannot be before the project start date.")
            if project.end_date and data['end_date'] > project.end_date:
                raise serializers.ValidationError("Episode end date cannot be after the project end date.")
        return data


class SequenceSerializer(serializers.ModelSerializer):
    episode_details = serializers.SerializerMethodField()

    class Meta:
        model = Sequence
        fields = ['slug', 'sequence_number', 'description', 'episode_details']

    def get_episode_details(self, obj):

        if obj.episode_id:
            return EpisodeSerializer(obj.episode_id).data
        return None
       
    def validate_sequence_number(self, value):
        """Ensure the sequence number is alphanumeric."""
        if not value.isalnum():
            raise serializers.ValidationError("Sequence number must be alphanumeric.")
        return value


class ShotSerializer(serializers.ModelSerializer):
    sequence_details = serializers.SerializerMethodField()
    # artist_assigned  = serializers.SerializerMethodField()
    
    class Meta:
        model = Shot
        fields = ['slug', 'shot_number', 'description', 'start_frame', 'end_frame', 'status', 'sequence_details']

    def get_sequence_details(self, obj):
        # print("line 70", obj.sequence_id)
        if obj.sequence_id:
            return SequenceSerializer(obj.sequence_id).data
        return None

    # def get_artist_assigned(self, obj):
    #     # print("line 79", obj.assign_artist)
    #     if obj.assign_artist:
    #         return ArtistInfoSerializer(obj.assign_artist).data
    #     return None    
    
    def validate(self, data):
        """Ensure the end frame is after the start frame."""
        if data['end_frame'] <= data['start_frame']:
            raise serializers.ValidationError("End frame must be greater than start frame.")
        return data




class ReferenceFileSerializer(serializers.ModelSerializer):

    # file_path = serializers.SerializerMethodField()

    # def get_file_path(self, obj):
        
    #     pass    

    class Meta:
        model = ReferenceFile
        fields = ['reference_type', 'file_path', 'version', 'description']


