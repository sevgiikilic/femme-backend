from rest_framework import serializers
from .models import User


class RequestPINSerializer(serializers.Serializer):
    email = serializers.EmailField()


class VerifyPINSerializer(serializers.Serializer):
    email = serializers.EmailField()
    pin = serializers.CharField(min_length=6, max_length=6)


class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ('id', 'email', 'name', 'date_joined')
        read_only_fields = ('id', 'email', 'date_joined')
