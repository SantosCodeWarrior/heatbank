from django.shortcuts import render, render_to_response
from django.template import RequestContext
from django.http import HttpResponse
from django.http import HttpResponseRedirect, HttpRequest
from hb import models
import json
from datetime import datetime, timedelta
import pprint
from django.views.decorators.csrf import csrf_exempt
from django.conf import settings
import pprint
from hb import check_user_type
import os
from hb import check_user_type

# def scanner_rob_template(request):
# 	if check_user_type.check_valid(request.user):
# 		pool_list = models.Pool.objects.all()
# 		ship_list=models.Ship.objects.all()
# 		return render_to_response("excel_automation/rob_upload_excel.html",{'ship_list':ship_list,'pool_list':pool_list})
# 	else:
# 		return HttpResponseRedirect('/hb/user_login')

@csrf_exempt
def rob_excel_upload(request):
	if check_user_type.check_valid(request.user):
		if request.FILES:
			file_name=request.POST['rob_name']
			dir_path=os.path.join(settings.PYTH_DIR,"Data/reports/")
			path = save_file(dir_path,request.FILES.get('file_upload'),file_name+".xlsx")
			if path == None:
				return HttpResponse(0)
			else:
				return HttpResponse("Done")
	else:
		return HttpResponseRedirect('/hb/user_login')

def save_file(dest_path, f, filename):
	# print "aaaaa"
	import os
	dest_path=os.path.join(dest_path,filename)
	original_name, file_extension = os.path.splitext(f.name)
	#print original_name
	if file_extension == ".xlsx":
		filename = filename + '-' + datetime.now().strftime('%Y-%m-%d-%H-%M-%S') + file_extension
		destination = open(dest_path, 'wb+')
		for chunk in f.chunks():
			destination.write(chunk)
		destination.close()
	else:
		filename = None
	# destination.write(f)
	return filename