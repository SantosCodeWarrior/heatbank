from django.core.management.base import BaseCommand, CommandError
# from vast.views_offline_forms import views_receive_data,send_email
import imaplib
import os
import sys
import email
from django.conf import settings
import datetime
from datetime import date,datetime,timedelta
from dateutil.parser import parse
import base64
from hb import models
from email.utils import parseaddr
import dateutil.parser
import sys, os,json
from django.db import connection

class Command(BaseCommand):
	help = 'GET MAIL'

	def add_arguments(self,parser):
		print('')
		# parser.add_argument('voyage_id')
		# parser.add_argument('--speed')
		# parser.add_argument('--port_stay')

	def handle(self, *args,**options):
		# speed     	= 	float(options['speed'])
		# port_stay 	= 	int(options['port_stay'])
		# voyage 	  	=	models.Voyage.objects.filter(id=voyage_id).first()
		read_content_from_mail()


def login_and_read_mail(email,password,u_id=None,mail="gmail"):
	if mail=="gmail":
		IMAP_server = "imap.gmail.com"
	else:
		IMAP_server = "imap.mail.yahoo.com"  # Yahoo IMAP server
	imap = imaplib.IMAP4_SSL(IMAP_server)

	try:
		status, summary = imap.login(email, password)
	except imaplib.IMAP4.error:
		print("Error logging into Mail")
		# send_email.send_error_mail(None,"login_error")
		#sys.exit(1)
	imap.select("Inbox")


	if u_id is not None:
		return None,imap
	uid 			= proc_last_mail_uid_from_file(email,'r')
	result, data 	= imap.uid('search', None, 'UID',str(int(uid)+1)+':*')

	if len(data[0].split())==1 and data[0].split()[0]==uid:
		return None,None
	if status == "OK":
		return data,imap
	else:
		return None,None



def read_content_from_mail(u_id=None):
	mail_server = "chm.mirror@gmail.com"
	data,imap   = login_and_read_mail(mail_server,'CHM1chm@123',u_id)
	if u_id :
		result,data = imap.uid('fetch',u_id,'(RFC822)')
		#print(" before ")
		raw_email 	= data[0][1]
		print("Raw email:=  ",raw_email)
		try:
			encoded_data,email_message = get_encoded_body_content_from_raw_email(raw_email,u_id)
		except:
			check_email_message = email.message_from_string(raw_email)
			if check_email_message.is_multipart():
				email_message = check_email_message.get_payload()[0].get_payload(decode=True)
				if email_message is None:
					email_message = check_email_message.get_payload()[0].get_payload(decode=True)
			else:
				email_message = check_email_message.get_payload()
			if isinstance(email_message, list):
				email_message = email_message[0].get_payload()

			email_message = str(email_message)
			return None,email_message
		#commented for testing pursposes
		return encoded_data,email_message
	u_ids = [u_id]
	if data is not None:
		u_ids = data[0].split()
	else:
		print("Send Email that no new mail received in the MIRROR")
		return
	# print(" udis  = ",u_ids)
	# print("data  = ",data)
	# return
	for u in u_ids:
		input_dict ={
		"encoded_data_status" : False,
		"status"			  : False,
		"email_date"		  : None,
		"email_rec_date"	  : None,
		"subject"			  : None,
		"report_date"		  : None,
		"u_id"				  : None,
		"email_sender"		  : None,
		"ship"				  : None,
		"error_msg"			  : None

		}
		result, data = imap.uid('fetch', u, '(RFC822)')
		raw_email =  data[0][1]

		input_dict["u_id"]=u;



		msg = email.message_from_string(raw_email)

		input_dict["subject"]=msg['subject']
		# print("just the subject:-",msg['subject'])
		# print("date:",msg['Date'])
		from_email_parser = parseaddr(msg["From"])
		if len(from_email_parser)>1:
			input_dict["email_sender"]=from_email_parser[1]
		else:
			input_dict["email_sender"]=from_email_parser[0]
		#input_dict["ship"] = get_ship_from_email(input_dict["email_sender"])

		try:
			email_date=parse(msg['Date'])
		except:
			#===========This is for particular date format "Tue, 8 Sep 2020 15:27:51 +0000 (GMT+00:00)"
			email_date = parse(msg['Date'].split("(")[0])
		# print("new date:   ",email_date)

		email_date = email_date+timedelta(hours=5.5)#to convert received date from UTC into local time
		input_dict['email_rec_date']=email_date
		try:
			encoded_data,_ = get_encoded_body_content_from_raw_email(raw_email,u)
			# save_email_mirror_status(input_dict)
			if encoded_data is None:
				input_dict["encoded_data_status"]=False
			else:
				input_dict["encoded_data_status"]=True
				rp_date=get_entity_from_mail(encoded_data,"date")
				input_dict["report_date"]=dateutil.parser.parse(rp_date)

			#below function submit the data into MIRROR Database and returns "1" if all good.
			final_sub = views_receive_data.save_data_from_mail(encoded_data,u_id=u)

			if final_sub == "1":
				input_dict["status"]=True
			else:
				input_dict["status"]=False

			input_dict["error_msg"]="No Error"

			save_email_mirror_status(input_dict)
			if final_sub !=None:
				proc_last_mail_uid_from_file(mail_server,'w',u)
			print("data updated in database")
		except Exception as e:
			exc_type, exc_obj, exc_tb = sys.exc_info()
			# print exc_type,exc_obj,exc_tb
			# fname = os.path.split(exc_tb.tb_frame.f_code.co_filename)[1]
			input_dict["status"]=False
			input_dict["encoded_data_status"]=False
			input_dict["error_msg"]=exc_type
			save_email_mirror_status(input_dict)
			proc_last_mail_uid_from_file(mail_server,'w',u)

def get_entity_from_mail(encoded_data,entity):
	decoded_data = base64.b64decode(encoded_data)
	decoded_data = json.loads(decoded_data)
	data 		 = decoded_data[entity]
	return data


def get_encoded_body_content_from_raw_email(raw_email,n):
	email_message 		= email.message_from_string(raw_email)
	if email_message.is_multipart():
		email_message 	= email_message.get_payload()[0].get_payload()
	else:
		email_message 	= email_message.get_payload()
	if isinstance(email_message,list):
		email_message   = email_message[0].get_payload()
	if isinstance(email_message,list):
		email_message   = email_message[0].get_payload()
	email_message 	= str(email_message)
	email_messages 	= email_message.split("below-")


	padd = False
	if "Encoded Data is above" in email_messages[1]:
		encoded_data   	= email_messages[1].split("Encoded Data is above")
		padd = True
	else:
		padd = False
		encoded_data   	= email_messages[1].split("------------------")

	OAD = False
	if "=0D=0A" in encoded_data[0]:
		OAD = True
	encoded_data    = encoded_data[0].split("\n")
	# print encoded_data,OAD
	if OAD:
		if encoded_data[0] == "--------------":
			del encoded_data[0]
		if padd:
			del encoded_data[-1]
	else:
		del encoded_data[0]
		if len(encoded_data[0])<=2:
			del encoded_data[0]

	final_encoded_data=""
	for e in encoded_data:
		e = e.replace("=0D=0A","").replace("=20","").replace("=","").replace("3D","==").replace("-","").replace(" ","")
		if "=20" in e or e=="\n" :
			continue
		final_encoded_data+=e


	new_enc_data = ""
	for e in final_encoded_data:
		# print e
		if e=="=":
			break
		new_enc_data+=e

	if new_enc_data[len(new_enc_data)-1]!='=':
		new_enc_data = new_enc_data+"=="

	if len(new_enc_data)%4!=0:
		new_enc_data+=len(new_enc_data)%4*"="
	check_decoded_data = base64.b64decode(new_enc_data)
	try:
		check_decoded_data = json.loads(check_decoded_data)
	except:
		first_index = check_decoded_data.index('{')
		last_index  = check_decoded_data.rindex('}')
		new_enc_data = check_decoded_data[first_index:last_index+1]
		new_enc_data = base64.b64encode(new_enc_data)

	get_data_save(check_decoded_data,n)
	return new_enc_data,email_message


def proc_last_mail_uid_from_file(mail_id,mode,data=None):
	mail_mapping={
		'chm.mirror@gmail.com'	: 'CHM1chm@123',
	}
	init_index={
		'chm.mirror@gmail.com'	:  1,
	}
	fil_name = mail_mapping[mail_id]
	return init_index[mail_id]

def save_email_mirror_status(input_dict):
	mirror_obj 						= models.email_mirror_status()
	mirror_obj.email_rec_date 		= input_dict['email_rec_date']
	mirror_obj.email_subject 		= input_dict['subject']
	mirror_obj.email_sender 		= input_dict['email_sender']
	mirror_obj.u_id 				= input_dict['u_id']
	mirror_obj.status 				= input_dict['status']
	mirror_obj.encoded_data_status 	= input_dict['encoded_data_status']
	mirror_obj.vessel 				= input_dict["ship"]
	mirror_obj.report_date 			= input_dict["report_date"]
	mirror_obj.email_date 			= input_dict["email_date"]
	mirror_obj.error_msg 			= input_dict["error_msg"]
	mirror_obj.source 				= "gmail"
	mirror_obj.save()

def read_content_from_mail(u_id=None):
	mail_server = "chm.mirror@gmail.com"
	data,imap   = login_and_read_mail(mail_server,'CHM1chm@123',u_id)
	if u_id :
		result,data = imap.uid('fetch',u_id,'(RFC822)')
		raw_email 	= data[0][1]
		try:
			encoded_data,email_message = get_encoded_body_content_from_raw_email(raw_email,u_id)
		except:
			check_email_message = email.message_from_string(raw_email)
			if check_email_message.is_multipart():
				email_message 	= check_email_message.get_payload()[0].get_payload(decode=True)
				if email_message is None:
					email_message = check_email_message.get_payload()[0].get_payload(decode=True)
			else:
				email_message = check_email_message.get_payload()
			if isinstance(email_message, list):
				email_message = email_message[0].get_payload()

			email_message = str(email_message)
			return None,email_message
		return encoded_data,email_message

	u_ids = [u_id]
	if data is not None:
		u_ids = data[0].split()
	else:
		print("Send Email that no new mail received in the MIRROR")
		return

	for u in u_ids:
		input_dict ={
		"encoded_data_status" : False,
		"status"			  : False,
		"email_date"		  : None,
		"email_rec_date"	  : None,
		"subject"			  : None,
		"report_date"		  : None,
		"u_id"				  : None,
		"email_sender"		  : None,
		"ship"				  : None,
		"error_msg"			  : None
		}

		result, data 		= imap.uid('fetch', u, '(RFC822)')
		raw_email 			= data[0][1]
		input_dict["u_id"] 	= u;
		#print('------',data[0][1])

		msg 					= email.message_from_string(raw_email)
		input_dict["subject"] 	= msg['subject']
		from_email_parser 		= parseaddr(msg["From"])
		if len(from_email_parser)>1:
			input_dict["email_sender"] = from_email_parser[1]
		else:
			input_dict["email_sender"] = from_email_parser[0]

		try:
			email_date = parse(msg['Date'])
		except:
			email_date = parse(msg['Date'].split("(")[0])

		email_date 						= email_date+timedelta(hours=5.5)
		input_dict['email_rec_date'] 	= email_date
		try:
			encoded_data,_ = get_encoded_body_content_from_raw_email(raw_email,u)
			if encoded_data is None:
				input_dict["encoded_data_status"] = False
			else:
				input_dict["encoded_data_status"] = True
				rp_date 					= get_entity_from_mail(encoded_data,"date")
				input_dict["report_date"] 	= dateutil.parser.parse(rp_date)

			print(encoded_data)

			input_dict["status"] 			= True
			input_dict["error_msg"] 		= "No Error"
			save_email_mirror_status(input_dict)

		except Exception as e:
			exc_type, exc_obj, exc_tb 			= sys.exc_info()
			input_dict["status"] 				= False
			input_dict["encoded_data_status"] 	= False
			input_dict["error_msg"] 			= exc_type
			save_email_mirror_status(input_dict)
			proc_last_mail_uid_from_file(mail_server,'w',u)


def get_entity_from_mail(encoded_data,entity):
	decoded_data = base64.b64decode(encoded_data)
	decoded_data = json.loads(decoded_data)

	if entity in decoded_data:
		data = decoded_data[entity]
	else:
		data = decoded_data["atd_loadport_date"]
	return data

def get_data_save(decoded_data,n):
	vs_name 						= decoded_data['dh_vname']
	voy_no 							= decoded_data['dh_voy_num']
	voyage      					= models.Voyage.objects.filter(ship__ship_name=vs_name,voyage_no=voy_no).order_by('-id').first()
	ch_db = models.mirror_database.objects.filter(get_uid=n).count()
	if ch_db>1:
		db = models.mirror_database(get_uid=n).first()
	else:
		db = models.mirror_database()

	db.vessel_id 	= int(voyage.ship_id)
	db.get_uid 	 	= n
	db.voyage_no    = voy_no
	db.voyage_id 	= voyage.id
	db.mirror_data  = str(decoded_data)
	db.save()

	if voyage!=None:
		voyage_id 					= voyage.id
		me_ae_cons  				= decoded_data['me_ae_cons']
		deck_steam  				= decoded_data['deck_steam']
		avg_vess_speed  			= decoded_data['avg_vess_speed']
		carg_heat  					= decoded_data['carg_heat']
		dht_wind_dir  				= decoded_data['dht_wind_dir']
		dht_sea_temp  				= decoded_data['dht_sea_temp']
		dht_etd_time  				= decoded_data['dht_etd_time']
		dht_next_port  				= decoded_data['dht_next_port']
		print('======',decoded_data['deck_wet'])
		try:
			deck_wet  				= decoded_data['deck_wet']
		except:
			deck_wet 				= 0

		try:
			dht_remarks  			= decoded_data['dht_remarks']
		except:
			dht_remarks 			= ""

		try:
			deck_cond  				= decoded_data['deck_cond']
		except:
			deck_cond 				= ""

		try:
			port_eta_date   		= decoded_data['dht_port_eta_date']
		except:
			port_eta_date 			= ""

		try:
			dht_lat  				= decoded_data['dht_lat']
		except:
			dht_lat 				= ""

		try:
			dht_lon  				= decoded_data['dht_lon']
		except:
			dht_lon 				= ""

		try:
			fo_rob  				= decoded_data['fo_rob']
		except:
			fo_rob 					= ""

		try:
			dck_steam_press 		= decoded_data['deck_steam_press']
		except:
			dck_steam_press 		= ""

		try:
			boil_non_cargo  		= decoded_data['boil_non_cargo']
		except:
			boil_non_cargo  		= ""

		try:
			dh_time  				= decoded_data['dh_time']
		except:
			dh_time  				= ""

		try:
			port_etd_date   		= decoded_data['dht_port_etd_date']
		except:
			port_etd_date   		= ""

		try:
			dht_air_temp    		= decoded_data['dht_air_temp']
		except:
			dht_air_temp    		= ""

		try:
			dht_wind_force  		= decoded_data['dht_wind_force']
		except:
			dht_wind_force  		= ""

		try:
			dh_date  				= decoded_data['dh_date']
		except:
			dh_date  				= ""

		try:
			dht_eta_time  			= decoded_data['dht_eta_time']
		except:
			dht_eta_time  			= ""

		print('------------>>>>>>>>',dh_date)
		dht_date       				= datetime.strptime(str(dh_date),"%m/%d/%Y").strftime('%Y-%m-%d')
		cargo_hsfox  				= float(decoded_data['rob_list']['hsfo']['hsfo_ae_circulation'])+float(decoded_data['rob_list']['hsfo']['hsfo_boiler_heating'])
		cargo_lsfox  				= float(decoded_data['rob_list']['lsfo']['lsfo_ae_circulation'])+float(decoded_data['rob_list']['lsfo']['lsfo_boiler_heating'])
		cargo_vlsfox 				= float(decoded_data['rob_list']['vlsfo']['vlsfo_ae_circulation'])+float(decoded_data['rob_list']['vlsfo']['vlsfo_boiler_heating'])
		cargo_ulsfox 				= float(decoded_data['rob_list']['ulsfo']['ulsfo_ae_circulation'])+float(decoded_data['rob_list']['ulsfo']['ulsfo_boiler_heating'])
		cargo_mgox   				= float(decoded_data['rob_list']['mgo']['mgo_ae_circulation'])+float(decoded_data['rob_list']['mgo']['mgo_boiler_heating'])
		cargo_lsmgox 				= float(decoded_data['rob_list']['lsmgo']['lsmgo_ae_circulation'])+float(decoded_data['rob_list']['lsmgo']['lsmgo_boiler_heating'])
		# cargo_lsmdox 				= float(decoded_data['rob_list']['lsmdo']['lsmgo_ae_circulation'])+float(decoded_data['rob_list']['lsmdo']['lsmgo_boiler_heating'])

		power_hsfo  				= decoded_data['rob_list']['hsfo']['hsfo_ae_circulation']
		power_lsfo  				= decoded_data['rob_list']['lsfo']['lsfo_ae_circulation']
		power_vlsfo 				= decoded_data['rob_list']['vlsfo']['vlsfo_ae_circulation']
		power_ulsfo 				= decoded_data['rob_list']['ulsfo']['ulsfo_ae_circulation']
		power_mgo   				= decoded_data['rob_list']['mgo']['mgo_ae_circulation']
		power_lsmgo 				= decoded_data['rob_list']['lsmgo']['lsmgo_ae_circulation']
		power_lsmdo 				= decoded_data['rob_list']['lsmdo']['lsmdo_ae_circulation']

		boiler_other_hsfo   		= decoded_data['rob_list']['hsfo']['hsfo_without_boiler']
		boiler_other_lsfo   		= decoded_data['rob_list']['lsfo']['lsfo_without_boiler']
		boiler_other_vlsfo  		= decoded_data['rob_list']['vlsfo']['vlsfo_without_boiler']
		boiler_other_ulsfo  		= decoded_data['rob_list']['ulsfo']['ulsfo_without_boiler']
		boiler_other_mgo    		= decoded_data['rob_list']['mgo']['mgo_without_boiler']
		boiler_other_lsmgo  		= decoded_data['rob_list']['lsmgo']['lsmgo_without_boiler']
		boiler_other_lsmdo  		= decoded_data['rob_list']['lsmdo']['lsmdo_without_boiler']

		hsfo_rob       				= decoded_data['rob_list']['hsfo']['hsfo_rob']
		lsfo_rob  					= decoded_data['rob_list']['lsfo']['lsfo_rob']
		vlsfo_rob  					= decoded_data['rob_list']['vlsfo']['vlsfo_rob']
		ulsfo_rob  					= decoded_data['rob_list']['ulsfo']['ulsfo_rob']
		mgo_rob  					= decoded_data['rob_list']['mgo']['mgo_rob']
		lsmgo_rob  					= decoded_data['rob_list']['lsmgo']['lsmgo_rob']

		hsfo_me 					= decoded_data['rob_list']['hsfo']['hsfo_me']
		lsfo_me 					= decoded_data['rob_list']['lsfo']['lsfo_me']
		lsmgo_me 					= decoded_data['rob_list']['lsmgo']['lsmgo_me']
		mgo_me 						= decoded_data['rob_list']['mgo']['mgo_me']
		vlsfo_me 					= decoded_data['rob_list']['vlsfo']['vlsfo_me']
		ulsfo_me 					= decoded_data['rob_list']['ulsfo']['ulsfo_me']

		hsfo_ae 					= decoded_data['rob_list']['hsfo']['hsfo_ae']
		lsfo_ae 					= decoded_data['rob_list']['lsfo']['lsfo_ae']
		lsmgo_ae 					= decoded_data['rob_list']['lsmgo']['lsmgo_ae']
		mgo_ae 						= decoded_data['rob_list']['mgo']['mgo_ae']
		lsmdo_ae 					= decoded_data['rob_list']['lsmdo']['lsmdo_ae']
		vlsfo_ae 					= decoded_data['rob_list']['vlsfo']['vlsfo_ae']
		ulsfo_ae 					= decoded_data['rob_list']['ulsfo']['ulsfo_ae']

		hsfo_others 				= decoded_data['rob_list']['hsfo']['hsfo_others']
		lsfo_others 				= decoded_data['rob_list']['lsfo']['lsfo_others']
		lsmgo_others 				= decoded_data['rob_list']['lsmgo']['lsmgo_others']
		mgo_others 					= decoded_data['rob_list']['mgo']['mgo_others']
		lsmdo_others 				= decoded_data['rob_list']['lsmdo']['lsmdo_others']
		vlsfo_others 				= decoded_data['rob_list']['vlsfo']['vlsfo_others']
		ulsfo_others 				= decoded_data['rob_list']['ulsfo']['ulsfo_others']

		dht_ID  = models.DHT_head.objects.filter(voyage_id=voyage_id,date=dht_date).first()
		if dht_ID!=None:
			db 	= models.DHT_head.objects.filter(voyage_id=voyage_id,date=dht_date).first()
			msg = 'already'
		else:
			db  = models.DHT_head()
			msg = 'ok'


		try:
			fo_cons = float(cargo_hsfo) + float(cargo_lsfo) + float(cargo_mgo) + float(cargo_lsmgo) + float(cargo_vlsfo) + float(cargo_ulsfo)
		except:
			fo_cons = 0.0

		try:
			dht_eta_date 	 = datetime.strptime(str(port_eta_date),"%m/%d/%Y %H:%M").strftime('%Y-%m-%d')
			dht_port_dates 	 = str(dht_eta_date)
		except:
			dht_eta_date     = None
			dht_port_dates   = None

		db.voyage_id 						= int(voyage_id)
		db.date 							= str(dht_date)
		try:
			db.boiler_cargo_heating_foc 	= fo_cons
		except:
			db.boiler_cargo_heating_foc 	= 0

		try:
			db.boiler_non_cargo_heating_foc = boil_non_cargo
		except:
			db.boiler_non_cargo_heating_foc = 0

		try:
			db.foc_me_aux 					= me_ae_cons
		except:
			db.foc_me_aux  					= 0

		try:
			db.fo_rob 						= fo_rob
		except:
			db.fo_rob 						= 0

		try:
			db.steam_pressure_dm 			= float(dck_steam_press)
		except:
			db.steam_pressure_dm 			= 0

		try:
			db.condensate_temp_dm 			= float(deck_cond)
		except:
			db.condensate_temp_dm 			= 0

		try:
			db.steam_temp_dm 				= float(deck_steam)
		except:
			db.steam_temp_dm 				= 0

		try:
			db.port_next 					= str(dht_next_port)
		except:
			db.port_next 	 				= "0"

		try:
			db.eta_next_port 				= dht_port_dates
		except:
			db.eta_next_port 				= None

		try:
		 	db.heating_hours 				= double(carg_heat)
		except:
			db.heating_hours 				= 0

		try:
			db.air_temp 					= (dht_air_temp)
		except:
			db.air_temp 					= None

		try:
			db.sea_temp 					= (dht_sea_temp)
		except:
			db.sea_temp 					= None

		try:
			db.wind_force 					= dht_wind_force
		except:
			db.wind_force 					= 0

		try:
			db.deck_wetness 				= (deck_wet)
		except:
			db.deck_wetness 				= 0

		try:
			db.wind_direction 				= dht_wind_dir
		except:
			db.wind_direction 				= 0

		try:
			db.lat 							= (dht_lon)
		except:
			db.lat 			 				= None

		try:
			db.lon 							= (dht_lat)
		except:
			db.lon 							= None

		try:
			db.vessel_speed 				= float(avg_vess_speed)
		except:
			db.vessel_speed 				= 0

		try:
			db.ch_FO 						= cargo_hsfox
		except:
			db.ch_FO 						= 0

		try:
			db.ch_LSFO 						= cargo_lsfox
		except:
			db.ch_LSFO 						= 0

		try:
			db.ch_MGO 						= cargo_mgox
		except:
			db.ch_MGO 						= 0

		try:
			db.ch_LSMGO 					= cargo_lsmgox
		except:
			db.ch_LSMGO 					= 0

		try:
			db.ch_vlsfo 					= cargo_vlsfox
		except:
			db.ch_vlsfo 					= 0

		try:
			db.ch_ulsfo 					= cargo_ulsfox
		except:
			db.ch_ulsfo 					= 0

		try:
			db.ch_total_consumption 		= fo_cons
		except:
			db.ch_total_consumption 		= 0

		try:
			db.eta_next_port_txt 			= (dht_port_dates)
		except:
			db.eta_next_port_txt 			= None

		try:
			db.remark 						= str(dht_remarks)
		except:
			db.remark 						= ""

		try:
			db.power_FO 					= power_hsfo
		except:
			db.power_FO 					= 0

		try:
			db.power_MGO 					= power_mgo
		except:
			db.power_MGO 					= 0

		try:
			db.power_LSMGO 					= power_lsmgo
		except:
			db.power_LSMGO 					= 0

		try:
			db.power_LSFO 					= power_lsfo
		except:
			db.power_LSFO 					= 0

		try:
			db.power_vlsfo 					= power_vlsfo
		except:
			db.power_vlsfo 					= 0

		try:
			db.power_ulsfo 					= power_ulsfo
		except:
			db.power_ulsfo 					= 0

		db.idl 							    = 0
		db.blank_dht 					    = None

		try:
		 	power_total_consumption  = float(power_hsfo) + float(power_mgo) + float(power_lsmgo) + float(power_lsfo) + float(power_vlsfo) + float(power_ulsfo)
		#dht_ID.power_LSMDO 				= power_lsmdo
		except:
			power_total_consumption  = 0.0
			dht_rob.cargo_hsfo    	 = 0.0 #hsfo_cargo
			dht_rob.cargo_lsfo    	 = 0.0 #lsfo_cargo
			dht_rob.cargo_lsmgo   	 = 0.0 #lsmgo_cargo
			dht_rob.cargo_mgo     	 = 0.0 #mgo_cargo
			dht_rob.cargo_mdo     	 = 0.0 #lsmdo_me #lsmdo_cargo
			dht_rob.cargo_vlsfo   	 = 0.0 #vlsfo_cargo
			dht_rob.cargo_ulsfo   	 = 0.0 #ulsfo_cargo

		try:
			db.power_total_consumption 	= power_total_consumption
		except:
			db.power_total_consumption 	= 0
			dht_rob.cargo_hsfo    		= cargo_hsfox #hsfo_cargo
			dht_rob.cargo_lsfo    		= cargo_lsfox #lsfo_cargo
			dht_rob.cargo_lsmgo   		= cargo_lsmgox #lsmgo_cargo
			dht_rob.cargo_mgo     		= cargo_mgox #mgo_cargo
			dht_rob.cargo_mdo     		= 0.0 #lsmdo_me #lsmdo_cargo
			dht_rob.cargo_vlsfo   		= cargo_vlsfox #vlsfo_cargo
			dht_rob.cargo_ulsfo   		= cargo_ulsfox #ulsfo_cargo
		db.save()


		check_dht_rob = models.DHT_ROBS.objects.filter(dht_id=db.id).count()
		if check_dht_rob>0:
		 	dht_rob = models.DHT_ROBS.objects.filter(dht_id=db.id).first()
		else:
		 	dht_rob = models.DHT_ROBS()

		dht_rob.rob_hsfo 	 = hsfo_rob
		dht_rob.rob_lsfo 	 = lsfo_rob
		dht_rob.rob_lsmgo 	 = lsmgo_rob
		dht_rob.rob_mgo 	 = mgo_rob
		dht_rob.rob_mdo 	 = 0.0 #lsmdo_rob
		dht_rob.rob_vlsfo 	 = vlsfo_rob
		dht_rob.rob_ulsfo 	 = ulsfo_rob

		dht_rob.me_hsfo   	 = hsfo_me
		dht_rob.me_lsfo		 = lsfo_me
		dht_rob.me_lsmgo	 = lsmgo_me
		dht_rob.me_mgo		 = mgo_me
		dht_rob.me_mdo		 = 0.0#lsmdo_me
		dht_rob.me_vlsfo	 = vlsfo_me
		dht_rob.me_ulsfo	 = ulsfo_me

		dht_rob.ae_hsfo 	 = hsfo_ae
		dht_rob.ae_lsfo 	 = lsfo_ae
		dht_rob.ae_lsmgo 	 = lsmgo_ae
		dht_rob.ae_mgo 		 = mgo_ae
		dht_rob.ae_mdo 		 = 0.0#lsmdo_ae
		dht_rob.ae_vlsfo 	 = vlsfo_ae
		dht_rob.ae_ulsfo 	 = ulsfo_ae

		dht_rob.other_hsfo    = hsfo_others
		dht_rob.other_lsfo    = lsfo_others
		dht_rob.other_lsmgo   = lsmgo_others
		dht_rob.other_mgo     = mgo_others
		dht_rob.other_mdo     = 0.0 #lsmdo_others
		dht_rob.other_vlsfo   = vlsfo_others
		dht_rob.other_ulsfo   = ulsfo_others

		dht_rob.tank_hsfo 	  = 0.0#hsfo_tank
		dht_rob.tank_lsfo 	  = 0.0#lsfo_tank
		dht_rob.tank_lsmgo 	  = 0.0#lsmgo_tank
		dht_rob.tank_mgo 	  = 0.0#mgo_tank
		dht_rob.tank_mdo 	  = 0.0#lsmdo_tank
		dht_rob.tank_vlsfo 	  = 0.0#vlsfo_tank
		dht_rob.tank_ulsfo 	  = 0.0#ulsfo_tank

		dht_rob.blst_hsfo  	  = 0.0 #hsfo_blst
		dht_rob.blst_lsfo  	  = 0.0 #lsfo_blst
		dht_rob.blst_lsmgo    = 0.0 #lsmgo_blst
		dht_rob.blst_mgo  	  = 0.0 #mgo_blst
		dht_rob.blst_mdo  	  = 0.0 #lsmdo_blst
		dht_rob.blst_vlsfo    = 0.0 #vlsfo_blst
		dht_rob.blst_ulsfo    = 0.0 #ulsfo_blst


		# dht_rob.cargo_hsfo    = cargo_hsfox #hsfo_cargo
		# dht_rob.cargo_lsfo    = cargo_lsfox #lsfo_cargo
		# dht_rob.cargo_lsmgo   = cargo_lsmgox #lsmgo_cargo
		# dht_rob.cargo_mgo     = cargo_mgox #mgo_cargo
		# dht_rob.cargo_mdo     = 0.0 #lsmdo_me #lsmdo_cargo
		# dht_rob.cargo_vlsfo   = cargo_vlsfox #vlsfo_cargo
		# dht_rob.cargo_ulsfo   = cargo_ulsfox #ulsfo_cargo

		dht_rob.boiler_other_hsfo 	 = boiler_other_hsfo
		dht_rob.boiler_other_lsfo 	 = boiler_other_lsfo
		dht_rob.boiler_other_lsmgo 	 = boiler_other_lsmgo
		dht_rob.boiler_other_mgo 	 = boiler_other_mgo
		dht_rob.boiler_other_mdo 	 = boiler_other_lsmdo
		dht_rob.boiler_other_vlsfo 	 = boiler_other_vlsfo
		dht_rob.boiler_other_ulsfo 	 = boiler_other_ulsfo

		dht_rob.power_hsfo			 = power_hsfo
		dht_rob.power_lsfo			 = power_lsfo
		dht_rob.power_lsmgo			 = power_lsmgo
		dht_rob.power_mgo			 = power_mgo
		dht_rob.power_mdo			 = 0.0#power_lsmdo
		dht_rob.power_vlsfo			 = power_vlsfo
		dht_rob.power_ulsfo			 = power_ulsfo
		dht_rob.dht_id 				 = db.id
		dht_rob.save()

		for key in decoded_data.keys():
			if key=='tank_list':
				for c in decoded_data[key]:
					cargo_grade_no 	= c['cargo_no']
					tak_name    	= models.Tank.objects.filter(tank_name=c['tank_name']).first()
					tankID 			= tak_name.id
					quantity 		= c['qty']
					rem_top 		= c['rem_top_temp']
					rem_mid 		= c['man_mid_temp']
					rem_bottom		= c['man_bott_temp']
					man_top 		= c['man_top_temp']
					man_mid 		= c['man_mid_temp']
					man_bottom 		= c['man_bott_temp']
					cond_temp 		= c['cond_temp']
					car_id     		= models.InitialReport.objects.filter(voyage=voyage,cargo_grade_no=c['cargo_no']).first()
					cargoID 		= car_id
					check_tank_wise = models.DHT_tank_wise.objects.filter(dht_head_id=db.id,tank_id=tankID).first()
					if check_tank_wise!=None:
					 	t = models.DHT_tank_wise.objects.filter(dht_head_id=db.id,tank_id=tankID).first()
					else:
					 	t = models.DHT_tank_wise()

					t.tank_id   	  = int(tankID)
					t.quantity  	  = float(quantity)
					t.cargo_id 		  = int(car_id.id)
					t.rt_top    	  = float(rem_top)
					t.rt_middle 	  = float(rem_mid)
					t.rt_bottom 	  = float(rem_bottom)
					t.mn_top    	  = float(man_top)
					t.mn_middle 	  = float(man_mid)
					t.mn_bottom 	  = float(man_bottom)
					t.condensate_temp = float(cond_temp)
					t.dht_head_id     = int(db.id)
					t.apportionment   = 1
					t.raise_temp 	  = None
					t.remote 		  = 0
					t.manual 		  = 0
					rt1 			  = rem_top
					rt2 			  = rem_mid
					rt3 			  = rem_bottom
					mt1 			  = man_top
					mt2 			  = man_mid
					mt3 			  = man_bottom
					sum_of_temp 	  = float(rt1)+float(rt2)+float(rt3)+float(mt1)+float(mt2)+float(mt3)
					a 				  = [float(rt1),float(rt2),float(rt3),float(mt1),float(mt2),float(mt3)]
					avg_length		  = [i for i in a if i !=0]
					avg 			  = len(avg_length)
					avg_temp 		  = float(sum_of_temp)/int(avg)
					t.avg_temp 	   	  = avg_temp
					t.save()
					print('----------DHT successfully updated',voyage,'----',db.id)


	if voyage!=None:
		voyage_id 		= voyage
		try:
			query   	= "SELECT SUM(boiler_cargo_heating_foc),voyage_id FROM hb_dht_head WHERE voyage_id='"+str(voyage_id)+"'"
			cursor 		= connection.cursor()
			cursor.execute(query)
			rw 	       	= cursor.fetchall()
			voyage_id  	= rw[0][1]
			foc_db	   	= models.Voyage.objects.filter(id=voyage_id)[0]
			if rw[0]:
				foc_db.foc_total_actual = round(rw[0][0],2)
			else:
				foc_db.foc_total_actual = 0
			foc_db.save()
		except:
			pass

		try:
			voyage_id 	= voyage.id
			query 		= "SELECT ID,date from hb_dht_head where voyage_id='"+str(voyage_id)+"' and DATE='"+str(dht_date)+"' and lat is not null"
			cursor 		= connection.cursor()
			cursor.execute(query)
			rows 		= cursor.fetchall()
			dhtdate 	= rows[0][1]
			dht_tank 	= models.DHT_tank_wise.objects.filter(dht_head_id = rows[0])
			voyage 		= models.Voyage.objects.filter(id=voyage_id)[0]
			grade 		= find_grade_temp(dht_tank,voyage.total_grades)
			for g in grade:
				if g['avg_temp']!=0:
					ir 					   	= models.InitialReport.objects.filter(voyage=voyage,cargo_grade_no=g['cargo_grade_no'])[0]
					ir.current_temp_actual  = round(g['avg_temp'],2)
					ir.save()
		except:
			pass

		try:
			QryDate    			= "SELECT MAX(date) as date FROM hb_cargoheatingplan WHERE voyage_id='"+str(voyage_id)+"' and update_date=(SELECT MAX(update_date) FROM hb_cargoheatingplan where voyage_id= '"+str(voyage_id)+"')"
			cursor 	   			= connection.cursor()
			cursor.execute(QryDate)
			compDate   			= cursor.fetchall()
			cte   				= models.Voyage.objects.filter(id=voyage_id)[0]
			cte.chp_update_date = compDate[0][0]
			cte.dht_update_date = dht_date
			cte.save()
		except:
			pass

def find_grade_temp(dht_tw, total_grades ):
	grade_temp = []
	for i in xrange(0, total_grades):
		temp = 0.0
		qty = 0.0
		name =''
		min_temp = 500
		grade_no=0
		for rec in dht_tw:
			try:
				if rec.cargo.cargo_grade_no == i+1:
					if (rec.avg_temp > 0):
						convert = ((rec.avg_temp))
						temp += convert * rec.quantity
					else:
						temp += rec.avg_temp * rec.quantity
					qty += rec.quantity
					name = rec.cargo.cargo_grade.cargo_grade_name
					# grade_no1 = rec.cargo.cargo_grade_no
					# print '==',grade_no1

					if(min_temp > rec.rt_top and rec.rt_top > 0):
						if rec.rt_top > 0:
							convert =  ((rec.avg_temp))
					  		min_temp =  convert
					  	else:
					  		min_temp = rec.rt_top

					if(min_temp > rec.rt_middle and rec.rt_middle > 0):
					  	if rec.rt_middle > 0:
							convert =  ((rec.avg_temp))
					  		min_temp =  convert
					  	else:
					  		min_temp = rec.rt_middle

					if(min_temp > rec.rt_bottom and rec.rt_bottom > 0):
					  	if rec.rt_bottom > 0:
							convert =  ((rec.avg_temp))
					  		min_temp =  convert
					  	else:
					  		min_temp = rec.rt_bottom

					if(min_temp > rec.mn_top and rec.mn_top > 0):
					  	if rec.mn_top > 0:
							convert =  ((rec.avg_temp))
					  		min_temp =  convert
					  	else:
					  		min_temp = rec.mn_top

					if(min_temp > rec.mn_middle and rec.mn_middle > 0):
					  	if rec.mn_middle > 0:
							convert =  ((rec.avg_temp))
					  		min_temp =  convert
					  	else:
					  		min_temp = rec.mn_middle

					if(min_temp > rec.mn_bottom and rec.mn_bottom > 0):
					  	if rec.mn_bottom > 0:
							convert =  ((rec.avg_temp))
					  		min_temp =  convert
					  	else:
					  		min_temp = rec.mn_bottom
			except:
				pass

		if min_temp == 500:
			min_temp = ''
		if qty == 0:
			temp = 0
		else:
			temp /= qty
		grade_temp.append({
			'avg_temp' : temp,
			'quantity' : qty,
			'name' : name,
			'min_temp' : min_temp,
			'cargo_grade_no' : i+1
			})

	return grade_temp