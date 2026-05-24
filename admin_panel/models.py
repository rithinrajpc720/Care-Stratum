"""admin_panel models — Department + admin meta."""
from django.db import models


class Department(models.Model):
    DEPARTMENT_ID = models.AutoField(primary_key=True)
    name = models.CharField(max_length=100, unique=True)
    description = models.TextField(blank=True)
    icon = models.CharField(max_length=50, blank=True, default='bi-hospital')
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'department'
        ordering = ['name']

    def __str__(self):
        return self.name
