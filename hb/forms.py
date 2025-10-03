# -*- coding: utf-8 -*-
from django import forms

class DocumentForm(forms.Form):
    docfile = forms.FileField(
        label='Select a file'
        #help_text='max. 42 megabytes'
    )


class CHPForm(forms.Form):
	docfile = forms.FileField(
		label='Select CHP file'
		)


class CHPDocuments(forms.Form):
	docfile = forms.FileField(
		label='Select Documents file'
		)


class CHPTemplate(forms.Form):
	chp_file = forms.FileField(
		label='Select Documents file'
		)