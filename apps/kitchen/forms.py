from django import forms

from apps.states import ChiTietOrder


class Operation(forms.Form):
    token = forms.UUIDField()
    action = forms.ChoiceField(choices=[(s, s) for s in (
        "start", "finish", "serve", "shortage", "cancel", "exchange", "free")])
    expected = forms.ChoiceField(choices=ChiTietOrder.choices)
    original = forms.IntegerField(min_value=1)
    quantity = forms.IntegerField(required=False, min_value=1)
    reason = forms.CharField(required=False, max_length=255)
    dish = forms.IntegerField(required=False, min_value=1)


class Decision(forms.Form):
    choice = forms.ChoiceField(choices=[("approve", "Duyệt"), ("reject", "Từ chối")])
    reason = forms.CharField(max_length=255)


class Stock(forms.Form):
    choice = forms.ChoiceField(choices=[("out", "Báo hết"), ("open", "Mở lại")])
    reason = forms.CharField(required=False, max_length=255)
