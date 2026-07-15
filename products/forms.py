from django import forms
from .models import DigitalProduct

class ProductUploadForm(forms.ModelForm):
    class Meta:
        model = DigitalProduct
        # 📌 Is fields list ke andar humne 'product_thumbnail' ko jod diya hai
        fields = [
            'title', 
            'description', 
            'category', 
            'price', 
            'product_thumbnail',  # 👈 Yeh nayi line humne add ki hai screenshot ke liye
            'source_code_zip', 
            'live_demo_url'
        ]
        
        # 🎨 Form inputs ko clean placeholders aur text boxes dene ke liye widgets setup
        widgets = {
            'description': forms.Textarea(attrs={'rows': 4, 'placeholder': 'Detail the technology stack used, setup instructions, and primary features of your code...'}),
            'title': forms.TextInput(attrs={'placeholder': 'e.g., Full E-Commerce React Website Template'}),
            'price': forms.NumberInput(attrs={'placeholder': '0.00'}),
            'live_demo_url': forms.URLInput(attrs={'placeholder': 'https://example.com'}),
        }
