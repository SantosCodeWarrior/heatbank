# -*- coding: utf-8 -*-
from __future__ import unicode_literals

from django.db import models, migrations


class Migration(migrations.Migration):

    dependencies = [
        ('hb', '0003_voyage_cancel_voyage'),
    ]

    operations = [
        migrations.AddField(
            model_name='eeoi',
            name='total_act_total',
            field=models.FloatField(null=True),
        ),
        migrations.AddField(
            model_name='eeoi',
            name='total_bench_total',
            field=models.FloatField(null=True),
        ),
    ]
