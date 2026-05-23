from django.db import models
from django.utils import timezone

class URLGroup(models.Model):
    name = models.CharField(max_length=100, unique=True)
    description = models.TextField(blank=True)
    rotation_type = models.CharField(max_length=20, choices=[
        ('sequential', 'Sequential'),
        ('random', 'Random'),
        ('weighted', 'Weighted'),
    ], default='sequential')
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.name

class URL(models.Model):
    group = models.ForeignKey(URLGroup, on_delete=models.CASCADE, related_name='urls')
    url = models.URLField(max_length=500)
    title = models.CharField(max_length=200, blank=True)
    weight = models.IntegerField(default=1)  # For weighted rotation
    click_count = models.IntegerField(default=0)
    last_used = models.DateTimeField(null=True, blank=True)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['created_at']

    def __str__(self):
        return f"{self.title or self.url}"

class RotationLog(models.Model):
    url = models.ForeignKey(URL, on_delete=models.CASCADE, related_name='logs')
    ip_address = models.GenericIPAddressField(null=True, blank=True)
    user_agent = models.TextField(blank=True)
    rotated_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.url.url} - {self.rotated_at}"