# -*- coding: utf-8 -*-
from __future__ import unicode_literals

from django.db import models, migrations


class Migration(migrations.Migration):

    dependencies = [
        ('hb', '0004_auto_20151010_0512'),
    ]

    operations = [
        migrations.AddField(
            model_name='cargoheatingplan',
            name='total_foc',
            field=models.FloatField(null=True),
        ),
    ]
