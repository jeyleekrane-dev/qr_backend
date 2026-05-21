import uuid
import os
import pyotp
from django.db import models
from django.contrib.auth.models import AbstractBaseUser, PermissionsMixin
from django.core.validators import EmailValidator
from django.utils import timezone
from django.utils.translation import gettext_lazy as _
from django.conf import settings
from django.core.mail import send_mail
from django.template.loader import render_to_string
from .managers import CustomUserManager
import os
from django.core.exceptions import ValidationError

# Helper function to generate the upload path for profile pictures


def user_profile_path(instance, filename):
    ext = filename.split('.')[-1]
    filename = f"profile.{ext}"
    return os.path.join('profiles', f'user_{instance.id}', filename)

# validate the image siz


def validate_image_size(image):
    max_size_mb = 2
    if image.size > max_size_mb * 1024 * 1024:
        raise ValidationError(
            "Image is too large, please upload an image not more that")

# The user Model.


class User(AbstractBaseUser, PermissionsMixin):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    email = models.EmailField(
        _('email address'),
        unique=True,
        validators=[EmailValidator(message=_('Enter a valid email address'))]
    )

    first_name = models.CharField(max_length=30, blank=True)
    last_name = models.CharField(max_length=30, blank=True)

    # Standard pyotp base32 is 32 chars
    otp_secret = models.CharField(max_length=32, blank=True, null=True)
    is_activated = models.BooleanField(default=False)

    is_student = models.BooleanField(default=True)
    is_teacher = models.BooleanField(default=False)
    device_info = models.CharField(
        max_length=255,
        unique=True,
        null=True,
        blank=True,
        help_text=_("Device's unique identifier (e.g., MAC address)")
    )

    profile_picture = models.ImageField(
        upload_to=user_profile_path,  # Fixed to use your helper function
        null=True,
        blank=True,
        validators=[validate_image_size],
        help_text=_("Profile picture for the user")
    )

    is_staff = models.BooleanField(default=False)
    is_active = models.BooleanField(default=True)
    date_joined = models.DateTimeField(default=timezone.now)

    device_id = models.CharField(
        max_length=255,
        unique=True,
        null=True,
        blank=True,
        help_text=_("Devices Mac address")
    )

    USERNAME_FIELD = 'email'
    REQUIRED_FIELDS = []

    objects = CustomUserManager()

    class Meta:
        verbose_name = _('User')
        verbose_name_plural = _('Users')
        ordering = ['-date_joined']

    def __str__(self):
        return self.email

    def create_otp_secret(self):
        if not self.otp_secret:
            self.otp_secret = pyotp.random_base32()
            self.save()
        return self.otp_secret

    def send_otp_email(self):
        self.create_otp_secret()  # Ensure secret exists
        # Give them 1 mins to use email OTP
        totp = pyotp.TOTP(self.otp_secret, interval=60)
        otp = totp.now()

        subject = 'Your Verification Code'
        # Ensure 'otp_email.html' exists in your templates folder
        html_message = render_to_string(
            'otp_email.html', {'otp': otp, 'user': self})

        send_mail(
            subject,
            "",  # Plain text message
            settings.DEFAULT_FROM_EMAIL,
            [self.email],
            html_message=html_message
        )

    def verify_otp(self, otp):
        if not self.otp_secret:
            return False
        totp = pyotp.TOTP(self.otp_secret, interval=60)
        # valid_window=1 allows for slight time differences between server/user
        return totp.verify(otp, valid_window=1)

    @property
    def get_full_name(self):
        return f"{self.first_name} {self.last_name}".strip()
