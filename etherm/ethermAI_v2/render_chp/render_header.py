from django.shortcuts import render, render_to_response
from django.http import HttpResponse
from django.http import HttpResponseRedirect, HttpRequest
from hb import models
import json
from datetime import datetime, timedelta
from django.contrib import messages
from django.template import RequestContext
from django.core import serializers
import numpy as np
from django.contrib.auth.models import User
import os
from django.views.decorators.csrf import csrf_exempt
from etherm.ethermAI_v2.Heat_Scheduling import Heat_schedule as heat_sch
import pprint
import operator


def prepare_plan_header(voy_id=2013):
	voyage=models.Voyage.objects.filter(id=voy_id).first()
	cargo_grade=models.InitialReport.objects.filter(voyage=voyage).order_by('cargo_grade_no')
	header_html=get_header_html_with_data(cargo_grade)
	header={
		'header_content':header_html.content,
	}
	
	# print plans
	return header

def get_header_html_with_data(cargo_grade):
	header={}
	for c in cargo_grade:
		header[c.id]={}
		header[c.id]['grade_no']=c.cargo_grade_no
		header[c.id]['grade_name']=c.cargo_grade.cargo_grade_name
		header[c.id]['quantity']=c.quantity
		header[c.id]['pour_point']=c.cargo_grade.pour_point
		header[c.id]['specific_gravity']=c.cargo_grade.specific_gravity
		header[c.id]['load_temp']=c.load_temp
		header[c.id]['transit_temp']=c.trans_temp
		header[c.id]['disch_temp']=c.discharge_temp
		header[c.id]['trans_temp_min']=c.ir_transit_temp_lb
		header[c.id]['trans_temp_max']=c.ir_transit_temp_ub
		header[c.id]['disch_temp']=c.discharge_temp
		header[c.id]['load_port']=c.load_port.port_name
		header[c.id]['disch_port']=c.discharge_port.port_name
		header[c.id]['etd_load_port']=c.etd_load_port
		header[c.id]['etd_disch_port']=c.etd_discharge_port
	header = sorted(header.items(), key=operator.itemgetter(0))
	# return header
	print header
	return render_to_response('render/plan_header.html',{'header':header})



def do_it():
	prepare_plan_header(2020)



