import random
import string
from django.contrib.auth.models import AbstractBaseUser, BaseUserManager, PermissionsMixin
from django.db import models
from django.utils import timezone
from django.conf import settings


class UserManager(BaseUserManager):
    def create_user(self, email, **extra):
        if not email:
            raise ValueError('Email zorunlu')
        email = self.normalize_email(email)
        user = self.model(email=email, **extra)
        user.set_unusable_password()
        user.save(using=self._db)
        return user

    def create_superuser(self, email, password=None, **extra):
        extra.setdefault('is_staff', True)
        extra.setdefault('is_superuser', True)
        user = self.create_user(email, **extra)
        if password:
            user.set_password(password)
            user.save(using=self._db)
        return user


class User(AbstractBaseUser, PermissionsMixin):
    email = models.EmailField(unique=True)
    name = models.CharField(max_length=120, blank=True)
    is_active = models.BooleanField(default=True)
    is_staff = models.BooleanField(default=False)
    date_joined = models.DateTimeField(default=timezone.now)

    USERNAME_FIELD = 'email'
    REQUIRED_FIELDS = []
    objects = UserManager()

    class Meta:
        verbose_name = 'Kullanıcı'
        verbose_name_plural = 'Kullanıcılar'

    def __str__(self):
        return self.email


class EmailPIN(models.Model):
    email = models.EmailField()
    pin = models.CharField(max_length=6)
    created_at = models.DateTimeField(auto_now_add=True)
    is_used = models.BooleanField(default=False)

    class Meta:
        verbose_name = 'Email PIN'
        ordering = ['-created_at']

    @classmethod
    def generate(cls, email):
        # Eski kullanılmamış PIN'leri iptal et
        cls.objects.filter(email=email, is_used=False).update(is_used=True)
        pin = ''.join(random.choices(string.digits, k=6))
        return cls.objects.create(email=email, pin=pin)

    def is_valid(self):
        expiry = getattr(settings, 'PIN_EXPIRY_MINUTES', 10)
        age = (timezone.now() - self.created_at).total_seconds() / 60
        return not self.is_used and age <= expiry

    def __str__(self):
        return f'{self.email} — {self.pin}'
