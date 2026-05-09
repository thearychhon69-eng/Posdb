from django import forms
from .models import OrderItem

class OrderItemForm(forms.ModelForm):
    """ទម្រង់សម្រាប់បញ្ចូលមុខទំនិញទៅក្នុងវិក្កយបត្រ"""
    
    class Meta:
        model  = OrderItem
        fields = ['product', 'quantity']

    def __init__(self, *args, **kwargs):
        """បង្ហាញចំនួនស្តុក និងតម្លៃក្នុងបញ្ជីជ្រើសរើស (Dropdown)"""
        super().__init__(*args, **kwargs)
        self.fields['product'].label_from_instance = lambda obj: \
            f"{obj.name} — ${obj.price} (ក្នុងស្តុកនៅសល់: {obj.stock})"

    def clean(self):
        """Validation: ឆែកមើលស្ថានភាពស្តុក និងបង្ហាញសារព្រមាន"""
        cleaned_data = super().clean()
        product = cleaned_data.get('product')
        quantity = cleaned_data.get('quantity')

        if product and quantity:
            # ១. បង្ហាញសារថា "អស់ស្តុក" ប្រសិនបើស្តុកស្មើ ០
            if product.stock <= 0:
                raise forms.ValidationError(
                    f"⚠️ មិនអាចលក់បានទេ! {product.name} គឺអស់ពីស្តុកហើយ (0)។ សូមបំពេញស្តុកថ្មីសិន។"
                )

            # ២. បង្ហាញសារថា "ស្តុកមិនគ្រប់" ប្រសិនបើលក់លើសចំនួនដែលមាន
            if quantity > product.stock:
                raise forms.ValidationError(
                    f"⚠️ ស្តុកមិនគ្រប់គ្រាន់! {product.name} នៅសល់តែ {product.stock} ប៉ុណ្ណោះ មិនអាចលក់ចំនួន {quantity} បានទេ។"
                )

        return cleaned_data

    def clean_quantity(self):
        """Validation: បរិមាណទិញត្រូវតែយ៉ាងតិច ១ (ការពារលេខ ០)"""
        qty = self.cleaned_data.get('quantity')
        if qty is not None and qty < 1:
            raise forms.ValidationError("ចំនួនលក់ត្រូវតែចាប់ពី ១ ឡើងទៅ!")
        return qty