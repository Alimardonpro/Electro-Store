from django import forms
from django.contrib.auth.forms import UserCreationForm, AuthenticationForm
from django.contrib.auth.models import User
from shop.models import Product, Category, UserProfile

# ==============================================================================
# Mahsulot formasi
# ==============================================================================
class ProductForm(forms.ModelForm):
    """
    3-topshiriq: Product modeli uchun forma klassi (Category bog'langan)
    """
    class Meta:
        model = Product
        fields = ['name', 'category', 'price', 'stock', 'description', 'image']
        widgets = {
            'name': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Mahsulot nomini kiriting (masalan: iPhone 16 Pro)',
            }),
            'category': forms.Select(attrs={
                'class': 'form-select',
            }),
            'price': forms.NumberInput(attrs={
                'class': 'form-control',
                'placeholder': 'Narxini kiriting (masalan: 14500000)',
                'step': '0.01',
            }),
            'stock': forms.NumberInput(attrs={
                'class': 'form-control',
                'placeholder': 'Ombordagi sonini kiriting (masalan: 10)',
            }),
            'description': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 3,
                'placeholder': 'Mahsulot haqida qisqacha ma\'lumot kiriting...',
            }),
            'image': forms.ClearableFileInput(attrs={
                'class': 'form-control',
            }),
        }
        labels = {
            'name': 'Mahsulot nomi',
            'category': 'Kategoriya',
            'price': 'Narxi (so\'m)',
            'stock': 'Ombordagi soni',
            'description': 'Mahsulot haqida',
            'image': 'Mahsulot rasmi',
        }

    def clean_price(self):
        price = self.cleaned_data.get('price')
        if price is not None and price <= 0:
            raise forms.ValidationError("Narx 0 dan katta (musbat son) bo'lishi kerak!")
        return price

    def clean_stock(self):
        stock = self.cleaned_data.get('stock')
        if stock is not None and stock < 0:
            raise forms.ValidationError("Ombordagi soni manfiy (0 dan kam) bo'lishi mumkin emas!")
        return stock


# ==============================================================================
# Ro'yxatdan o'tish (UserCreationForm)
# ==============================================================================
class UserRegisterForm(UserCreationForm):
    """
    UserCreationForm asosida ro'yxatdan o'tish formasi
    """
    phone = forms.CharField(
        max_length=32,
        required=False,
        label="Telefon raqamingiz",
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': '+998 90 123 45 67',
        }),
    )

    class Meta:
        model = User
        fields = ['username', 'first_name', 'email']

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            field.widget.attrs.update({'class': 'form-control'})

        self.fields['username'].help_text = "Harflar, raqamlar va @/./+/-/_ belgilaridan iborat bo'lishi mumkin."
        if 'password1' in self.fields:
            self.fields['password1'].help_text = "Kamida 8 ta belgi va raqamlardan iborat bo'lishi kerak."


# ==============================================================================
# Kirish formasi (AuthenticationForm)
# ==============================================================================
class UserLoginForm(AuthenticationForm):
    """
    Login uchun AuthenticationForm
    """
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            field.widget.attrs.update({'class': 'form-control'})
