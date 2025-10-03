from django.shortcuts import render,render_to_response
from hb import models
from django.http import HttpResponse
import json
from django.db.models import Count
from django.db import connection
from datetime import date,timedelta,datetime
from collections import Counter
import numpy as np
from django.shortcuts import render_to_response
from django.contrib.auth import authenticate, login
from django.shortcuts import render_to_response
from django.template import RequestContext
from django.http import HttpResponseRedirect
from django.core.urlresolvers import reverse
from champ.forms import DocumentForm
from django.contrib.auth.models import User
import os

# Create your views here.
def CHPlist(request):
	# and models.Users.objects.filter(user = request.user)[0].user_type == 'admin'
	if request.user.is_authenticated() and models.Users.objects.filter(user = request.user)[0].user_type == 'admin':
		ship_list = models.Ship.objects.all()
		if request.method == 'POST':
			form = DocumentForm(request.POST, request.FILES)
			if form.is_valid():
				newdoc              = models.chp_uploader()
				newdoc.ship         = request.POST['ship_list']
				newdoc.voyage_no    = request.POST['voyage_list']
				filename            = request.FILES['docfile']
				filename=str(filename)
				n=filename.index('.')
				s=filename[n+1:len(filename)]
				if s=="pdf":
					print 'ok'
				else:
					return HttpResponse("<script>alert('Excel file not allowed.'); window.location.href='/champ/CHPlist';</script>")
				voyage              = models.Voyage.objects.filter(ship_id=request.POST['ship_list'],voyage_no=request.POST['voyage_list']).exclude(pv_complete_date=None)[0]
				v                   = voyage.id

				check_already_chp 	= models.chp_uploader.objects.filter(voyage_id=v).count()
				if check_already_chp>0:
					update_upload_chp = models.chp_uploader.objects.filter(voyage_id=v).first()
					update_upload_chp.docQ88 = request.FILES['docfile']
					#update_upload_chp.upload_date = datetime.now().date()
					update_upload_chp.save()
					date11  = datetime.now() - timedelta(days=120)
					date1   = date11.strftime('%Y-%m-%d')
					cursor  = connection.cursor()
					query	= "SELECT vg.id,vg.pv_complete_date,up.docQ88 from hb_initialreport ir join hb_cargo_grade cg on ir.cargo_grade_id=cg.id join hb_voyage vg on vg.ID=ir.voyage_id join hb_voyage_manager vm on vm.id=vg.voyage_manager_id join hb_ship sh on vg.ship_id=sh.id join hb_pool pl on sh.pool_id=pl.id join hb_client cl on cl.ID=pl.client_id join hb_eeoi ee on ee.cargo_id=ir.id left join hb_chp_uploader up on ee.voyage_id=up.voyage_id WHERE vg.pv_complete_date<'"+str(date1)+"' GROUP BY vg.id order by ir.eta_discharge_port DESC"

					cursor.execute(query)
					completed_voyages	= cursor.fetchall()
					for x in completed_voyages:
						voyage_id = x[0]
						if x[2]:
 							filename	  = x[2]
							try:
								#os.remove(filename)
								print '_______e',filename
							except:
								pass

						#dele_e = models.chp_uploader.objects.filter(voyage_id=voyage_id)
						#dele_e.delete()
				else:
					newdoc.types        = 0
					newdoc.voyage_id    = v
					newdoc.save()
					#newdoc.upload_date = datetime.now().date()
					newdoc.docQ88 = request.FILES['docfile']
					newdoc.save()
					date11  = datetime.now() - timedelta(days=120)
					date1   = date11.strftime('%Y-%m-%d')
					cursor  = connection.cursor()
					query	= "SELECT vg.id,vg.pv_complete_date,up.docQ88 from hb_initialreport ir join hb_cargo_grade cg on ir.cargo_grade_id=cg.id join hb_voyage vg on vg.ID=ir.voyage_id join hb_voyage_manager vm on vm.id=vg.voyage_manager_id join hb_ship sh on vg.ship_id=sh.id join hb_pool pl on sh.pool_id=pl.id join hb_client cl on cl.ID=pl.client_id join hb_eeoi ee on ee.cargo_id=ir.id left join hb_chp_uploader up on ee.voyage_id=up.voyage_id WHERE vg.pv_complete_date<'"+str(date1)+"' GROUP BY vg.id order by ir.eta_discharge_port DESC"
					cursor.execute(query)
					completed_voyages	= cursor.fetchall()
					for x in completed_voyages:
						voyage_id = x[0]
						if x[2]:
							filename	  = x[2]
							try:
								#os.remove(filename)
								print '______x',filename
							except:
								pass

						#dele_e = models.chp_uploader.objects.filter(voyage_id=voyage_id)
						#dele_e.delete()
				doc_file 			  = models.chp_uploader.objects.filter(voyage_id=v).first()
				check_log 			  = models.upload_chp_log()
				check_log.upload_date = datetime.now().date()
				check_log.docQ88      = doc_file.docQ88
				check_log.ship 		  = request.POST['ship_list']
				check_log.voyage_no   = request.POST['voyage_list']
				check_log.types 	  = 0
				check_log.voyage_id   = v
				check_log.save()
			return HttpResponseRedirect(reverse('CHPlist'))
		else:
			form = DocumentForm()
			documents = models.chp_uploader.objects.all()
			return render_to_response('champ/data_display/CHPlist.html',{'documents': documents, 'form': form,'ship_list':ship_list},context_instance=RequestContext(request))
	elif request.user.is_authenticated():
		return HttpResponseRedirect('/champ/current_voyage')
	else:
		return HttpResponseRedirect('/champ/user_login')



def voyage_selecthandler(request):
    if request.user.is_authenticated():
    	id_ship   = request.GET['id']
    	#ship_name = models.Ship.objects.filter(id=id_ship)[0]
    	voyages   = models.Voyage.objects.filter(ship_id=id_ship).exclude(pv_complete_date=None)
    	voyage_list = []
    	for vg in voyages:
    		voyage_list.append({
    			'voyage_id': vg.id,
    			'voyage_no': vg.voyage_no,
    			})
    	context = {
    		'voyage_list' : voyage_list,
    	}
    	return HttpResponse(json.dumps(context))
    elif request.user.is_authenticated():
        return HttpResponseRedirect('/champ/current_voyage')
    else:
      return HttpResponseRedirect('/champ/user_login')

def old_chp_delete(request):
	if request.user.is_authenticated() and models.Users.objects.filter(user = request.user)[0].user_type == 'admin':
		date11  = datetime.now() - timedelta(days=120)
		date1   = date11.strftime('%Y-%m-%d')
		cursor  = connection.cursor()
		query	= "SELECT vg.id,vg.pv_complete_date,up.docQ88 from hb_initialreport ir join hb_cargo_grade cg on ir.cargo_grade_id=cg.id join hb_voyage vg on vg.ID=ir.voyage_id join hb_voyage_manager vm on vm.id=vg.voyage_manager_id join hb_ship sh on vg.ship_id=sh.id join hb_pool pl on sh.pool_id=pl.id join hb_client cl on cl.ID=pl.client_id join hb_eeoi ee on ee.cargo_id=ir.id left join chp_uploader up on ee.voyage_id=up.voyage_id WHERE vg.pv_complete_date<='"+str(date1)+"' GROUP BY vg.id order by ir.eta_discharge_port DESC"
		cursor.execute(query)
		completed_voyages	= cursor.fetchall()
		for x in completed_voyages:
			voyage_id = x[0]
			if x[2]:
				filename = x[2]
				os.remove(filename)
			#dele_e = models.chp_uploader.objects.filter(voyage_id=voyage_id)
			#dele_e.delete()
		return HttpResponse(json.dumps('done'))
	elif request.user.is_authenticated():
		return HttpResponseRedirect('/champ/current_voyage')
	else:
		return HttpResponseRedirect('/champ/user_login')

def view_chp_upload_log(request):
	if request.user.is_authenticated() and models.Users.objects.filter(user = request.user)[0].user_type == 'admin':
		log = models.upload_chp_log.objects.all()
		log_array = []
		for x in log:
			ship_details = models.Ship.objects.filter(id=x.ship).first()
			complete     = models.Voyage.objects.filter(id=x.voyage_id).first()
			#url 		 = "/static/documents/"+str(x.docQ88)[-44:]
		    #pdf 		 = str(x.docQ88)[-44:]
			#pdf 		 = str(x.docQ88)[-45:]
			static_folder = str(x.docQ88).split("/documents/")
			pdf 		  = static_folder[1]
			url 		 = "/static/champ_static/documents/"+str(pdf)

			try:
			    pv_date = complete.pv_complete_date
			except:
			    pv_date = None


			log_array.append({
				'ship' 			 : ship_details.ship_name,
				'voyage_no' 	 : x.voyage_no,
				'docQ88'    	 : x.docQ88,
				'type' 			 : x.types,
				'voyage_id' 	 : x.voyage_id,
				'complete_date'  : pv_date,
				'upload_date'    : x.upload_date,
				'url' 			 : url,
				'pdf' 			 : pdf,
				})
		context={
		'log_array' : log_array
		}
		return render_to_response('champ/data_display/admin/old_chp.html',context)
	elif request.user.is_authenticated():
		return HttpResponseRedirect('/champ/current_voyage')
	else:
		return HttpResponseRedirect('/champ/user_login')
