from rest_framework import serializers
from .models import User
from .models import Student

class StudentCreateSerializer(serializers.Serializer):
    name = serializers.CharField()
    username = serializers.CharField()
    password = serializers.CharField()
    roll_no = serializers.CharField()
    parent_phone = serializers.CharField()
    class_id = serializers.IntegerField()