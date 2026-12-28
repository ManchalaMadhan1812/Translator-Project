from django.contrib.auth.models import User
from django.db import models


class TranslationHistory(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="translation_history")
    source_language = models.CharField(max_length=2)
    target_language = models.CharField(max_length=2)
    source_text = models.TextField()
    translated_text = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]
