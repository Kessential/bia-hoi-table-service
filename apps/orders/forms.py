from django import forms


class Opening(forms.Form):
    guests = forms.IntegerField(min_value=1, max_value=2147483647, label="Số khách thực tế")
    ticket = forms.CharField(max_length=20, required=False)


class Item(forms.Form):
    dish = forms.IntegerField(min_value=1, max_value=2147483647)
    note = forms.CharField(required=False, max_length=255)
    quantity = forms.IntegerField(min_value=1, max_value=2147483647)


class Batch(forms.Form):
    operation = forms.UUIDField(required=False)
    source = forms.IntegerField(required=False, min_value=1)
    token = forms.UUIDField()
    items = forms.JSONField()

    def clean_items(self):
        rows = self.cleaned_data["items"]
        if not isinstance(rows, list) or not rows:
            raise forms.ValidationError("Chọn ít nhất một món.")
        result = []
        for row in rows:
            if not isinstance(row, dict):
                raise forms.ValidationError("Dòng món không hợp lệ.")
            form = Item(row)
            if not form.is_valid():
                raise forms.ValidationError("Kiểm tra mã món, số lượng và ghi chú (tối đa 255 ký tự).")
            values = form.cleaned_data
            result.append((values["dish"], values["note"], values["quantity"]))
        return result
