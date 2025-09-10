# ===== d_link/forms.py =====
from django import forms
from .models import Program, DownloadLink

class DownloadLinkForm(forms.ModelForm):
    class Meta:
        model = DownloadLink
        fields = ['program', 'recipient']
        widgets = {
            'recipient': forms.EmailInput(attrs={'class': 'form-control'}),
            'program': forms.Select(attrs={'class': 'form-control'}),
        }
        labels = {
            'program': 'プログラム',
            'recipient': '受信者のメールアドレス',
        }