
# ============== models.py ==============
from django.db import models
from django.contrib.auth.models import User

class Donor(models.Model):
    BLOOD_GROUPS = [
        ('A+', 'A+'), ('A-', 'A-'),
        ('B+', 'B+'), ('B-', 'B-'),
        ('AB+', 'AB+'), ('AB-', 'AB-'),
        ('O+', 'O+'), ('O-', 'O-'),
    ]
    
    full_name = models.CharField(max_length=200)
    email = models.EmailField()
    phone = models.CharField(max_length=15)
    blood_group = models.CharField(max_length=3, choices=BLOOD_GROUPS)
    age = models.IntegerField()
    address = models.TextField()
    city = models.CharField(max_length=100)
    state = models.CharField(max_length=100)
    last_donation_date = models.DateField(null=True, blank=True)
    medical_conditions = models.TextField(blank=True)
    registered_date = models.DateTimeField(auto_now_add=True)
    
    def __str__(self):
        return f"{self.full_name} - {self.blood_group}"
    
    class Meta:
        ordering = ['-registered_date']


class CampOrganization(models.Model):
    organization_name = models.CharField(max_length=200)
    contact_person = models.CharField(max_length=200)
    email = models.EmailField()
    phone = models.CharField(max_length=15)
    address = models.TextField()
    city = models.CharField(max_length=100)
    state = models.CharField(max_length=100)
    requested_date = models.DateTimeField(auto_now_add=True)
    camp_date = models.DateField()
    expected_donors = models.IntegerField()
    special_requirements = models.TextField(blank=True)
    status = models.CharField(max_length=20, default='pending')
    
    def __str__(self):
        return self.organization_name
    
    class Meta:
        ordering = ['-requested_date']
