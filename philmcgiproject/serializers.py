from rest_framework import serializers

class BaseSerializer(serializers.ModelSerializer):
    class Meta:
        fields = '__all__'  # Automatically include all model fields