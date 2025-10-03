# -*- coding: utf-8 -*-
from __future__ import unicode_literals

from django.db import models, migrations


class Migration(migrations.Migration):

    dependencies = [
        ('hb', '0008_auto_20151120_1208'),
    ]

    operations = [
        migrations.AlterField(
            model_name='dht_head',
            name='eta_next_port',
            field=models.CharField(max_length=200, null=True),
        ),
    ]
