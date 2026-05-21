from rest_framework import serializers
from .models import User
from django.contrib.auth import get_user_model
from rest_framework_simplejwt.serializers import TokenObtainPairSerializer
from django.utils.translation import gettext_lazy as _
import attrs
from rest_framework import status
from rest_framework_simplejwt.tokens import RefreshToken
from rest_framework_simplejwt.exceptions import TokenError


class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ['id', 'email', 'first_name', 'last_name',
                  'is_student', 'is_teacher', 'profile_picture']


class UserRegistrationSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True, required=True, style={
                                     'input_type': 'password'})

    # confirmm_password since we want to confirm the password during registration, we add this field to the serializer. It is write-only and required, and we set the input type to 'password' for better user experience in forms.
    confirm_password = serializers.CharField(
        write_only=True, required=True, style={'input_type': 'password'})

    class Meta:
        model = User
        fields = ['email', 'first_name', 'last_name', 'password',
                  'is_student', 'is_teacher', 'profile_picture', 'confirm_password', 'device_info']

    def validate(self, attrs):
        # check if the password and confirm_password fields match. If they don't, we raise a validation error with a message indicating that the passwords do not match.
        if attrs['password'] != attrs['confirm_password']:
            raise serializers.ValidationError(
                {"password": _("Your password do not match.")})
        return attrs

    def create(self, validated_data):
        # Remove confirm_password from validated_data since it's not needed for user creation
        validated_data.pop('confirm_password', None)
        # Use the create_user method of the User model to create a new user instance with the validated data. This method will handle password hashing and any other necessary user creation logic defined in the User model.
        return User.objects.create_user(**validated_data)

# CUSTOMIZING MY JWT SO IT RETURNS USER ID, FIRST_NAME ,LASTNAME AD PROFILE PICTURE TOGETHHER WITH THE ACCESS AND REFRESH TOKEN


class CustomTokenObtainPairSerializer(TokenObtainPairSerializer):
    # customizes jwt
    def validate(self, data):
        data = super().validate(data)
        data['user'] = {
            'id': self.user.id,
            'email': self.user.email,
            'first_name': self.user.first_name,
            'last_name': self.user.last_name,
            'profile_picture': self.user.profile_picture.url if self.user.profile_picture else None
        }
        return data


class LogoutSerializer(serializers.Serializer):

    refresh = serializers.CharField()

    default_error_messages = {
        'bad_token': 'Token is invalid or expired.'
    }

    def validate(self, attrs):

        self.token = attrs['refresh']

        return attrs

    def save(self, **kwargs):

        try:

            RefreshToken(self.token).blacklist()

        except TokenError:

            self.fail('bad_token')
