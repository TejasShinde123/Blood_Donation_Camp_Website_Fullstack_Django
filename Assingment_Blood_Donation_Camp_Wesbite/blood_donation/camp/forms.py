
# ============== forms.py ==============
from django import forms
from .models import Donor, CampOrganization

class DonorForm(forms.ModelForm):
    class Meta:
        model = Donor
        fields = ['full_name', 'email', 'phone', 'blood_group', 'age', 
                  'address', 'city', 'state', 'last_donation_date', 'medical_conditions']
        widgets = {
            'last_donation_date': forms.DateInput(attrs={'type': 'date'}),
            'medical_conditions': forms.Textarea(attrs={'rows': 4}),
            'address': forms.Textarea(attrs={'rows': 3}),
        }

class CampOrgForm(forms.ModelForm):
    class Meta:
        model = CampOrganization
        fields = ['organization_name', 'contact_person', 'email', 'phone', 
                  'address', 'city', 'state', 'camp_date', 'expected_donors', 'special_requirements']
        widgets = {
            'camp_date': forms.DateInput(attrs={'type': 'date'}),
            'special_requirements': forms.Textarea(attrs={'rows': 4}),
            'address': forms.Textarea(attrs={'rows': 3}),
        }

