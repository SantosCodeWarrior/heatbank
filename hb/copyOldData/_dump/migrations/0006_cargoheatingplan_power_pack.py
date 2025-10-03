# -*- coding: utf-8 -*-
from __future__ import unicode_literals

from django.db import models, migrations


class Migration(migrations.Migration):

    dependencies = [
        ('hb', '0005_cargoheatingplan_total_foc'),
    ]

    operations = [
        migrations.AddField(
            model_name='cargoheatingplan',
            name='power_pack',
            field=models.FloatField(null=True),
        ),
    ]
