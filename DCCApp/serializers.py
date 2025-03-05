
from rest_framework import serializers 
from .models import DCCApp, FileTemplate


class DCCAppSerializer(serializers.ModelSerializer):
    class Meta:
        model = DCCApp
        fields = ['id', 'name', 'slug', 'category', 'version', 'working_format', 'output_format', 'render_engine', 'default_config']

    def validate_supported_output_formats(self, value):
        """Ensure supported output formats are valid extensions."""
        formats = value.split(',')
        for fmt in formats:
            if not fmt.startswith('.'):
                raise serializers.ValidationError(f"Invalid format: {fmt}. Formats must start with a dot (e.g., '.obj').")
        return value




class FileTemplateSerializer(serializers.ModelSerializer):
    class Meta:
        model = FileTemplate
        fields = ['id', 'project', 'slug', 'task_type', 'department', 'template_path', 'filename_template', 'output_format']

    def validate_template_path(self, value):
        """Ensure the template path contains required placeholders."""
        required_placeholders = ['{project}', '{task}', '{shot}', '{version}']
        missing = [ph for ph in required_placeholders if ph not in value]
        if missing:
            raise serializers.ValidationError(f"Missing placeholders: {', '.join(missing)}.")
        return value