from django.shortcuts import render,render_to_response
from hb import models
from django.http import HttpResponse
import json
from django.db.models import Count
from django.db import connection
from datetime import date,timedelta,datetime
from collections import Counter
import numpy as np
import decimal
#for uploading
from django.shortcuts import render_to_response
from django.template import RequestContext
from django.http import HttpResponseRedirect
from django.core.urlresolvers import reverse
##############################################
import xlsxwriter
from openpyxl import load_workbook
from openpyxl import Workbook
from openpyxl.compat import range
from openpyxl.cell import get_column_letter
import os
import time
from openpyxl.styles import PatternFill, Border, Side, Alignment, Protection, Font
from openpyxl.worksheet.properties import WorksheetProperties, PageSetupProperties
from openpyxl.styles import Color, Fill
from openpyxl.cell import Cell
from openpyxl.styles.borders import Border, Side
from shutil import copyfile
import shutil
from openpyxl.styles import Style
from django.views.decorators.csrf import csrf_exempt
from django.contrib.auth.models import User
from django.contrib.auth import authenticate,login

from hb import check_user_type

def submit_cargo_grade_kv(request):
    if check_user_type.check_valid(request.user):
        grade_list = models.Cargo_Grade.objects.all().exclude(cargo_grade_name=1).exclude(cargo_grade_name=2)
        grade   = []
        for sh in grade_list:
            grade.append({
            'grade_name' : sh.cargo_grade_name,
            'id'		: sh.id
            })

        port = models.Port.objects.all()
        port_list = []
        for p in port:
            port_list.append({
                'id'  : p.id,
                'port_name' : p.port_name
                })

        context={
        'grade'   : grade,
        'port_list' : port_list,
        }

        return render_to_response('data_display/cargo_grade_kv.html',context)
    else:
        return HttpResponseRedirect('/hb/user_login')

def submit_kv_details(request):
    if check_user_type.check_valid(request.user):
        port_id     = json.loads(request.GET['port_id'])
        grade_id    = json.loads(request.GET['grade_id'])
        kv_value    = json.loads(request.GET['kv_value'])
        cargo_temp  = json.loads(request.GET['cargo_tmp'])
        check_kv    = models.Cargo_Grade_KV.objects.filter(Port_id=port_id,cargo_grade_id=grade_id,KV=kv_value).count()
        if check_kv>0:
            return HttpResponse(json.dumps('Already updated.'))
        else:
            submit_kv                   = models.Cargo_Grade_KV()
            submit_kv.Port_id           = port_id
            submit_kv.cargo_grade_id    = grade_id
            submit_kv.CargoTemp         = cargo_temp
            submit_kv.KV                = kv_value
            submit_kv.save()
            return HttpResponse(json.dumps('done'))
    else:
        return HttpResponseRedirect('/hb/user_login')

def view_kv_details(request):
    if check_user_type.check_valid(request.user):
        kv_details = models.Cargo_Grade_KV.objects.all()
        kv_array = []
        s_no = 1
        for k in kv_details:
            kv_array.append({
            'cargo_grade' : k.cargo_grade.cargo_grade_name,
            'port_name'   : k.Port.port_name,
            'kv_temp'     : k.KV,
            'cargo_temp'  : k.CargoTemp,
            's_no'        : s_no,
            'port_id'     : k.Port_id,
            'grade_id'    : k.cargo_grade_id,
            'id'          : k.id

            })
            s_no+=1
        context={
        'kv_array' : kv_array
        }
        return HttpResponse(json.dumps(kv_array))
    else:
        return HttpResponseRedirect('/hb/user_login')


def update_kv_details(request):
    if check_user_type.check_valid(request.user):
        update_kv_temp                    = request.GET['kv_temp']
        update_cargo_temp                 = request.GET['cargo_temp']
        update_port_id                    = request.GET['port_id']
        update_grade_id                   = request.GET['grade_id']
        update_id                         = request.GET['id']
        update_kv_details                 = models.Cargo_Grade_KV.objects.filter(id=update_id).first()
        update_kv_details.KV              = update_kv_temp
        update_kv_details.CargoTemp       = update_cargo_temp
        update_kv_details.Port_id         = update_port_id
        update_kv_details.cargo_grade_id  = update_grade_id
        update_kv_details.save()
        return HttpResponse(json.dumps('update'))
    else:
        return HttpResponseRedirect('/hb/user_login')

def kv_calc(request):
    if check_user_type.check_valid(request.user):
        grade_list = models.Cargo_Grade.objects.all().exclude(cargo_grade_name=1).exclude(cargo_grade_name=2)
        grade      = []
        for sh in grade_list:
            grade.append({
            'grade_name' : sh.cargo_grade_name,
            'id'         : sh.id,
            })
        context={
        'grade' : grade,
        }
        return render_to_response('kv_calc.html',context)
    else:
        return HttpResponseRedirect('/hb/user_login')


def function_kv_calc(request):
    if check_user_type.check_valid(request.user):
        gradeID    = json.loads(request.GET['grade_id'])
        kv_array   = []
        check =    models.Cargo_Grade_KV.objects.filter(cargo_grade_id=gradeID).count()
        if check>1:
            cargo_temp1 = models.Cargo_Grade_KV.objects.filter(cargo_grade_id=gradeID).order_by('id').first()
            cargo_temp2 = models.Cargo_Grade_KV.objects.filter(cargo_grade_id=gradeID).order_by('-id').first()
            kv_array.append({
                'ct1' : cargo_temp1.CargoTemp,
                'ct2' : cargo_temp2.CargoTemp,
                'kv1' : cargo_temp1.KV,
                'kv2' : cargo_temp2.KV,
                'dis' : ''
                })
        else:
            cargo_temp1 = models.Cargo_Grade_KV.objects.filter(cargo_grade_id=gradeID).first()
            kv_array.append({
                'ct1' : cargo_temp1.CargoTemp,
                'kv1'  : cargo_temp1.KV,
                'dis'  : 'none'
                })

        context={
        'kv_array' : kv_array,
        }
        return HttpResponse(json.dumps(kv_array))
    else:
        return HttpResponseRedirect('/hb/user_login')

def delete_kv_details(request):
    if check_user_type.check_valid(request.user):
        getID = request.GET['id']
        models.Cargo_Grade_KV.objects.filter(id=getID).delete()
        return HttpResponse(json.dumps('done'))
    else:
        return HttpResponseRedirect('/hb/user_login')
