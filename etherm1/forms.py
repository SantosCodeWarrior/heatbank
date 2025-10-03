# -*- coding: utf-8 -*-
from django import forms

# class DocumentForm(forms.Form):
#     docfile = forms.FileField(
#         label='Select dp file'
#         #help_text='max. 42 megabytes'
#     )


class WeatherForm(forms.Form):
	docfile = forms.FileField(
		label='Select weather file'
		)

# class DP2(forms.Form):
# 	docfile = forms.FileField(
# 		label='Select dp and weather_grid file'
# 		)


