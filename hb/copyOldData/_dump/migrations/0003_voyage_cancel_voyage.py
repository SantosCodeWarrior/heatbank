# -*- coding: utf-8 -*-
from __future__ import unicode_literals

from django.db import models, migrations


class Migration(migrations.Migration):

    dependencies = [
        ('hb', '0002_voyage_con_cal'),
    ]

    operations = [
        migrations.AddField(
            model_name='voyage',
            name='cancel_voyage',
            field=models.IntegerField(null=True),
        ),
    ]
