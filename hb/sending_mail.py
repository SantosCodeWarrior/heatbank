from django.core.management.base import BaseCommand, CommandError
from django.shortcuts import render
from django.shortcuts import render, render_to_response
from django.http import HttpResponse
from django.http import HttpResponseRedirect, HttpRequest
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
import time

# class Command(BaseCommand):
# 	help 	= 'Fetch Email automatically'
# 	def add_argument(self,parser):
# 		pass

# 	def handle(self,*args,**options):
# 		data  = "---------------------Encoded Data is below--------------eyJkaF92bmFtZSI6IkRlbW8gU2hpcCIsImRoX3ZveV9udW0iOiIiLCJkaF9kYXRlIjoiIiwiZGhfdGltZSI6IiIsInRvdGFsX2NvbnMiOiI0LjUiLCJkaHRfcmVtYXJrcyI6IiIsImJvaWxfbm9uX2NhcmdvIjoiMS4yIiwibWVfYWVfY29ucyI6IjAiLCJjYXJnX2hlYXQiOiIwIiwiZGh0X3NlYV90ZW1wIjoiMTIiLCJkaHRfYWlyX3RlbXAiOiIyMiIsImRodF93aW5kX2ZvcmNlIjoiMSIsImRodF93aW5kX2RpciI6IjQ1IiwiZGVja193ZXQiOiIxIiwiZm9fcm9iIjoiMTUxIiwiZGVja19jb25kIjoiMCIsImRlY2tfc3RlYW0iOiIwIiwiZGh0X2xhdCI6IjAiLCJkaHRfbG9uIjoiMCIsImF2Z192ZXNzX3NwZWVkIjoiMCIsImRlY2tfc3RlYW1fcHJlc3MiOiIwIiwiZGh0X25leHRfcG9ydCI6IjAiLCJkaHRfcG9ydF9ldGFfZGF0ZSI6IjA4LzMxLzIwMjAgIiwiZGh0X2V0YV90aW1lIjoiIiwiZGh0X3BvcnRfZXRkX2RhdGUiOiIwOC8xOC8yMDIwICIsImRodF9ldGRfdGltZSI6IiIsImhzZm9fYmxfY29ucyI6IjQuNSIsImxzZm9fYmxfY29ucyI6IjAiLCJtZ29fYmxfY29ucyI6IjAiLCJsc21nb19ibF9jb25zIjoiMCIsImhzZm9fYWVfY29ucyI6IjAiLCJsc2ZvX2FlX2NvbnMiOiIwIiwibWdvX2FlX2NvbnMiOiIwIiwibHNtZ29fYWVfY29ucyI6IjAiLCJoc2ZvX3B3X2NvbnMiOiIwIiwibHNmb19wd19jb25zIjoiMCIsIm1nb19wd19jb25zIjoiMCIsImxzbWdvX3B3X2NvbnMiOiIwIiwidGFua19saXN0IjpbeyJ0YW5rX25hbWUiOiIxUCIsInRhbmtfcXVhbnQiOiIyNTgwIiwiY2FyZ29fZ3JhZGUiOiI5MyIsInJlbV90b3BfdGVtcCI6IjQ1IiwicmVtX21pZF90ZW1wIjoiNTEiLCJyZW1fYm90dF90ZW1wIjoiNTIiLCJtYW5fdG9wX3RlbXAiOiI1MSIsIm1hbl9taWRfdGVtcCI6IjUxIiwibWFuX2JvdHRfdGVtcCI6IjUxIiwidGFua19jb25kX3RlbXAiOiI1MSJ9LHsidGFua19uYW1lIjoiMVMiLCJ0YW5rX3F1YW50IjoiMjU4MCIsImNhcmdvX2dyYWRlIjoiMCIsInJlbV90b3BfdGVtcCI6IjQ1IiwicmVtX21pZF90ZW1wIjoiNjUiLCJyZW1fYm90dF90ZW1wIjoiNTUiLCJtYW5fdG9wX3RlbXAiOiI1NSIsIm1hbl9taWRfdGVtcCI6IjY1IiwibWFuX2JvdHRfdGVtcCI6IjQ0IiwidGFua19jb25kX3RlbXAiOiI1MSJ9LHsidGFua19uYW1lIjoiMlAiLCJ0YW5rX3F1YW50IjoiMjU4MCIsImNhcmdvX2dyYWRlIjoiMCIsInJlbV90b3BfdGVtcCI6IjM1IiwicmVtX21pZF90ZW1wIjoiNTUiLCJyZW1fYm90dF90ZW1wIjoiNTEiLCJtYW5fdG9wX3RlbXAiOiI1MyIsIm1hbl9taWRfdGVtcCI6IjU1IiwibWFuX2JvdHRfdGVtcCI6IjUxIiwidGFua19jb25kX3RlbXAiOiIxNSJ9LHsidGFua19uYW1lIjoiMlMiLCJ0YW5rX3F1YW50IjoiMjU4MCIsImNhcmdvX2dyYWRlIjoiMCIsInJlbV90b3BfdGVtcCI6IjQ1IiwicmVtX21pZF90ZW1wIjoiNTEiLCJyZW1fYm90dF90ZW1wIjoiNTIiLCJtYW5fdG9wX3RlbXAiOiI1MyIsIm1hbl9taWRfdGVtcCI6IjU1IiwibWFuX2JvdHRfdGVtcCI6IjUxIiwidGFua19jb25kX3RlbXAiOiI1MSJ9LHsidGFua19uYW1lIjoiM1AiLCJ0YW5rX3F1YW50IjoiMjU4MCIsImNhcmdvX2dyYWRlIjoiMCIsInJlbV90b3BfdGVtcCI6IjUxIiwicmVtX21pZF90ZW1wIjoiNTEiLCJyZW1fYm90dF90ZW1wIjoiNTIiLCJtYW5fdG9wX3RlbXAiOiI1MyIsIm1hbl9taWRfdGVtcCI6IjU1IiwibWFuX2JvdHRfdGVtcCI6IjU0IiwidGFua19jb25kX3RlbXAiOiI1NSJ9LHsidGFua19uYW1lIjoiM1MiLCJ0YW5rX3F1YW50IjoiMjU4MCIsImNhcmdvX2dyYWRlIjoiMCIsInJlbV90b3BfdGVtcCI6IjU1IiwicmVtX21pZF90ZW1wIjoiNTEiLCJyZW1fYm90dF90ZW1wIjoiNTIiLCJtYW5fdG9wX3RlbXAiOiI1MyIsIm1hbl9taWRfdGVtcCI6IjU1IiwibWFuX2JvdHRfdGVtcCI6IjU2IiwidGFua19jb25kX3RlbXAiOiI1MSJ9LHsidGFua19uYW1lIjoiNFAiLCJ0YW5rX3F1YW50IjoiMjU4MCIsImNhcmdvX2dyYWRlIjoiMCIsInJlbV90b3BfdGVtcCI6IjU1IiwicmVtX21pZF90ZW1wIjoiNTEiLCJyZW1fYm90dF90ZW1wIjoiNTIiLCJtYW5fdG9wX3RlbXAiOiI1MyIsIm1hbl9taWRfdGVtcCI6IjU1IiwibWFuX2JvdHRfdGVtcCI6IjU1IiwidGFua19jb25kX3RlbXAiOiI1NSJ9LHsidGFua19uYW1lIjoiNFMiLCJ0YW5rX3F1YW50IjoiMjU4MCIsImNhcmdvX2dyYWRlIjoiMCIsInJlbV90b3BfdGVtcCI6IjU1IiwicmVtX21pZF90ZW1wIjoiNTEiLCJyZW1fYm90dF90ZW1wIjoiNTIiLCJtYW5fdG9wX3RlbXAiOiI1MyIsIm1hbl9taWRfdGVtcCI6IjU1IiwibWFuX2JvdHRfdGVtcCI6IjUxIiwidGFua19jb25kX3RlbXAiOiI1NSJ9LHsidGFua19uYW1lIjoiNVAiLCJ0YW5rX3F1YW50IjoiMjU4MCIsImNhcmdvX2dyYWRlIjoiMCIsInJlbV90b3BfdGVtcCI6IjU1IiwicmVtX21pZF90ZW1wIjoiNTEiLCJyZW1fYm90dF90ZW1wIjoiNTIiLCJtYW5fdG9wX3RlbXAiOiI1MyIsIm1hbl9taWRfdGVtcCI6IjU1IiwibWFuX2JvdHRfdGVtcCI6IjUxIiwidGFua19jb25kX3RlbXAiOiI1NSJ9LHsidGFua19uYW1lIjoiNVMiLCJ0YW5rX3F1YW50IjoiMjU4MCIsImNhcmdvX2dyYWRlIjoiMCIsInJlbV90b3BfdGVtcCI6IjQ1IiwicmVtX21pZF90ZW1wIjoiNTEiLCJyZW1fYm90dF90ZW1wIjoiNTIiLCJtYW5fdG9wX3RlbXAiOiI1MyIsIm1hbl9taWRfdGVtcCI6IjU1IiwibWFuX2JvdHRfdGVtcCI6IjUxIiwidGFua19jb25kX3RlbXAiOiI1NSJ9LHsidGFua19uYW1lIjoiNlAiLCJ0YW5rX3F1YW50IjoiMjU4MCIsImNhcmdvX2dyYWRlIjoiMCIsInJlbV90b3BfdGVtcCI6IjU0IiwicmVtX21pZF90ZW1wIjoiNTEiLCJyZW1fYm90dF90ZW1wIjoiNTIiLCJtYW5fdG9wX3RlbXAiOiI1MyIsIm1hbl9taWRfdGVtcCI6IjU1IiwibWFuX2JvdHRfdGVtcCI6IjUxIiwidGFua19jb25kX3RlbXAiOiI1NSJ9LHsidGFua19uYW1lIjoiNlMiLCJ0YW5rX3F1YW50IjoiMjU4MCIsImNhcmdvX2dyYWRlIjoiMCIsInJlbV90b3BfdGVtcCI6IjU0IiwicmVtX21pZF90ZW1wIjoiNTEiLCJyZW1fYm90dF90ZW1wIjoiNTIiLCJtYW5fdG9wX3RlbXAiOiI1NCIsIm1hbl9taWRfdGVtcCI6IjU1IiwibWFuX2JvdHRfdGVtcCI6IjUxIiwidGFua19jb25kX3RlbXAiOiI1NSJ9LHsidGFua19uYW1lIjoiU2xvcCBQIiwidGFua19xdWFudCI6IjI1ODAiLCJjYXJnb19ncmFkZSI6IjAiLCJyZW1fdG9wX3RlbXAiOiI1NCIsInJlbV9taWRfdGVtcCI6IjUxIiwicmVtX2JvdHRfdGVtcCI6IjUyIiwibWFuX3RvcF90ZW1wIjoiNTUiLCJtYW5fbWlkX3RlbXAiOiI1NSIsIm1hbl9ib3R0X3RlbXAiOiI1MSIsInRhbmtfY29uZF90ZW1wIjoiNTQifSx7InRhbmtfbmFtZSI6IlNsb3AgUyIsInRhbmtfcXVhbnQiOiIyNTgwIiwiY2FyZ29fZ3JhZGUiOiIwIiwicmVtX3RvcF90ZW1wIjoiNTQiLCJyZW1fbWlkX3RlbXAiOiI1MSIsInJlbV9ib3R0X3RlbXAiOiI1MiIsIm1hbl90b3BfdGVtcCI6IjU2IiwibWFuX21pZF90ZW1wIjoiNTUiLCJtYW5fYm90dF90ZW1wIjoiNTEiLCJ0YW5rX2NvbmRfdGVtcCI6IjU0In1dLCJkZXBfbGlzdCI6W3siYXZnX3RlbXAiOiIiLCJkZXBfZGF0ZSI6IiIsImRlcF90aW1lIjoiIiwiZnJvbV9kYXRlIjoiIiwiZnJvbV90aW1lIjoiIiwidG9fZGF0ZSI6IiIsInRvX3RpbWUiOiIifSx7ImF2Z190ZW1wIjoiIiwiZGVwX2RhdGUiOiIiLCJkZXBfdGltZSI6IiIsImZyb21fZGF0ZSI6IiIsImZyb21fdGltZSI6IiIsInRvX2RhdGUiOiIiLCJ0b190aW1lIjoiIn0seyJhdmdfdGVtcCI6IiIsImRlcF9kYXRlIjoiIiwiZGVwX3RpbWUiOiIiLCJmcm9tX2RhdGUiOiIiLCJmcm9tX3RpbWUiOiIiLCJ0b19kYXRlIjoiIiwidG9fdGltZSI6IiJ9LHsiYXZnX3RlbXAiOiIiLCJkZXBfZGF0ZSI6IiIsImRlcF90aW1lIjoiIiwiZnJvbV9kYXRlIjoiIiwiZnJvbV90aW1lIjoiIiwidG9fZGF0ZSI6IiIsInRvX3RpbWUiOiIifSx7ImF2Z190ZW1wIjoiIiwiZGVwX2RhdGUiOiIiLCJkZXBfdGltZSI6IiIsImZyb21fZGF0ZSI6IiIsImZyb21fdGltZSI6IiIsInRvX2RhdGUiOiIiLCJ0b190aW1lIjoiIn0seyJhdmdfdGVtcCI6IiIsImRlcF9kYXRlIjoiIiwiZGVwX3RpbWUiOiIiLCJmcm9tX2RhdGUiOiIiLCJmcm9tX3RpbWUiOiIiLCJ0b19kYXRlIjoiIiwidG9fdGltZSI6IiJ9LHsiYXZnX3RlbXAiOiIiLCJkZXBfZGF0ZSI6IiIsImRlcF90aW1lIjoiIiwiZnJvbV9kYXRlIjoiIiwiZnJvbV90aW1lIjoiIiwidG9fZGF0ZSI6IiIsInRvX3RpbWUiOiIifSx7ImF2Z190ZW1wIjoiIiwiZGVwX2RhdGUiOiIiLCJkZXBfdGltZSI6IiIsImZyb21fZGF0ZSI6IiIsImZyb21fdGltZSI6IiIsInRvX2RhdGUiOiIiLCJ0b190aW1lIjoiIn0seyJhdmdfdGVtcCI6IiIsImRlcF9kYXRlIjoiIiwiZGVwX3RpbWUiOiIiLCJmcm9tX2RhdGUiOiIiLCJmcm9tX3RpbWUiOiIiLCJ0b19kYXRlIjoiIiwidG9fdGltZSI6IiJ9LHsiYXZnX3RlbXAiOiIiLCJkZXBfZGF0ZSI6IiIsImRlcF90aW1lIjoiIiwiZnJvbV9kYXRlIjoiIiwiZnJvbV90aW1lIjoiIiwidG9fZGF0ZSI6IiIsInRvX3RpbWUiOiIifV19------------------Encoded Data is above--------------"
# 		print '------',self
# 		read_content_from_mail()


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
		# sys.exit(0)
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

	#mail_server = "chm.mirror@bwesglobal.com"
	#data,imap   = login_and_read_mail(mail_server,'wgwufiecwfklluub',u_id)
	if u_id:
		result,data = imap.uid('fetch',u_id,'(RFC822)')
		raw_email 	= data[0][1]
		#print '--------',data,'----',result
		try:
			encoded_data,email_message = get_encoded_body_content_from_raw_email(raw_email)
		except:
			email_message = email.message_from_string(raw_email)
			if email_message.is_multipart():
				email_message = email_message.get_payload()[0].get_payload()
			else:
				email_message = email_message.get_payload()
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

		try:
			result, data 			      = imap.uid('fetch', u, '(RFC822)')
			raw_email 				      = data[0][1]
			input_dict["u_id"] 		      = u;
			#print '--------',input_dict["u_id"]
			encoded_data 			      = get_encoded_body_content_from_raw_email(raw_email)
			msg 					      = email.message_from_string(raw_email)
			input_dict["subject"] 	      = msg['subject']
			from_email_parser 		      = parseaddr(msg["From"])
			if len(from_email_parser)>1:
				input_dict["email_sender"]= from_email_parser[1]
			else:
				input_dict["email_sender"]= from_email_parser[0]
			#input_dict["ship"] 		  = get_ship_from_email(input_dict["email_sender"])
			email_date 					  = parse(msg['Date'])
			email_date 					  = email_date+timedelta(hours=5.5)#to convert received date from UTC into local time
			input_dict['email_rec_date']  = email_date
			#save_email_mirror_status(input_dict)
			#if encoded_data is None:
			input_dict["encoded_data_status"]=True
			#else:
			#	input_dict["encoded_data_status"]=True
			rp_date 					= get_entity_from_mail(encoded_data,"date")
			input_dict["report_date"] 	= dateutil.parser.parse(rp_date)
			#below function submit the data into MIRROR Database and returns "1" if all good.
			final_sub = views_receive_data.save_data_from_mail(encoded_data,u_id=u)
			if final_sub == "1":
				input_dict["status"]=True
			else:
				input_dict["status"]=False

			input_dict["error_msg"]="No Error"

			#save_email_mirror_status(input_dict)
			if final_sub !=None:
				proc_last_mail_uid_from_file(mail_server,'w',u)
			# print("data updated in database")
		except Exception as e:
			exc_type, exc_obj, exc_tb = sys.exc_info()
			#print exc_type,exc_obj,exc_tb
			# fname = os.path.split(exc_tb.tb_frame.f_code.co_filename)[1]
			input_dict["status"]=False
			input_dict["encoded_data_status"]=False
			input_dict["error_msg"]=exc_type
			#save_email_mirror_status(input_dict)
			proc_last_mail_uid_from_file(mail_server,'w',u)

# def get_ship_from_email(ship_email):

# 	ship = models.Ship.objects.filter(master_email__icontains=ship_email).first()
# 	return ship


def get_entity_from_mail(encoded_data,entity):
	# before_mail=email.message_from_string(raw_email)
	decoded_data = base64.b64decode(encoded_data)
	decoded_data = json.loads(decoded_data)
	# if before_mail is email.is_multipart():
	# 	for data in decoded_data:
	# 		if decoded_data[data]==entity:
	# 			data=decoded_data[data+1]
	# 			return data
	# else:
	data = decoded_data[entity]
	return data


def get_encoded_body_content_from_raw_email(raw_email):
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
		encoded_data  = email_messages[1].split("Encoded Data is above")
		padd = True
	else:
		padd = False
		encoded_data   	= email_messages[1].split("------------------")

	if "=3D=3D" in encoded_data[0]:
		encoded_data    = encoded_data[0].replace("=3D=3D","==")
		decoded_data = json.loads(base64.b64decode(encoded_data))
		get_data_save(decoded_data)
	else:
		final_encoded_data=""
		for e in encoded_data:
			e = e.replace("-------------","")
			if "=20" in e or e=="\n":
				continue
			final_encoded_data+=e
			decoded_data = json.loads(base64.b64decode(final_encoded_data))
			#get_dht_details = base64.b64decode(encoded_data)
			get_data_save(decoded_data)


	# OAD = False
	# if "=3D=3D" in encoded_data[0]:
	# 	OAD = True
	# 	encoded_data    = encoded_data[0].split("\n")

	# if "\r\n\r\n" in encoded_data[0]:
	# 	OAD = True
	# 	encoded_data    = encoded_data[0].split("\n")

	# if "\r" in encoded_data[0]:
	# 	OAD = True
	# 	encoded_data    = encoded_data[0].split("\n")

	# if OAD:
	# 	if encoded_data[0] == "--------------":
	# 		del encoded_data[0]
	# 	if padd:
	# 		del encoded_data[-1]
	# else:
	# 	del encoded_data[0]
	# 	del encoded_data[0]
	# final_encoded_data=""
	# for e in encoded_data:
	# 	e = e.replace("-------------","")
	# 	if "=20" in e or e=="\n":
	# 		continue
	# 	final_encoded_data+=e
	# 	decoded_data = json.loads(base64.b64decode(final_encoded_data))
	# 	#get_dht_details = base64.b64decode(encoded_data)
	# 	get_data_save(decoded_data)

# 	final_encoded_data=""
# 	for e in encoded_data:
# 		e = e.replace("-------------","")
# 		if "=20" in e or e=="\n" :
# 			continue
# 		final_encoded_data+=e

# 	decoded_data = json.loads(base64.b64decode(final_encoded_data))
# 	#get_dht_details = base64.b64decode(encoded_data)
# 	get_data_save(decoded_data)
	new_enc_data = ""
	for e in final_encoded_data:
		if e=="=":
			break
		new_enc_data+=e
	if new_enc_data[len(new_enc_data)-1]!='=':
		new_enc_data = new_enc_data +"=="
	if len(new_enc_data)%4!=0:
		new_enc_data+=len(new_enc_data)%4*"="
	return new_enc_data,email_message

def proc_last_mail_uid_from_file(mail_id,mode,data=None):
	mail_mapping={
	#'santosh@bwesglobal.com'	: 'mr_uid',
	'chm.mirror@gmail.com'	: 'CHM1chm@123',
	#'chm.mirror@bwesglobal.com'	: 'wgwufiecwfklluub',
	}
	init_index={
	#'santosh@bwesglobal.com'	: 1,
	'chm.mirror@gmail.com'		:  1,
	}
	fil_name = mail_mapping[mail_id]
	return init_index[mail_id]

#def save_email_mirror_status(input_dict):

	# mirror_obj = models.email_mirror_status()
	# mirror_obj.email_rec_date = input_dict['email_rec_date']
	# mirror_obj.email_subject = input_dict['subject']
	# mirror_obj.email_sender = input_dict['email_sender']
	# mirror_obj.u_id=input_dict['u_id']
	# mirror_obj.status=input_dict['status']
	# mirror_obj.encoded_data_status=input_dict['encoded_data_status']
	# mirror_obj.vessel= input_dict["ship"]
	# mirror_obj.report_date=input_dict["report_date"]
	# mirror_obj.email_date=input_dict["email_date"]
	# mirror_obj.error_msg=input_dict["error_msg"]
	# mirror_obj.source = "gmail"
	# mirror_obj.save()

def do_it(request):	#sender_mail
	email     = 'chm.mirror@gmail.com'
	password  = 'CHM1chm@123'
	#email     = 'chm.mirror@bwesglobal.com'
	#password  = 'wgwufiecwfklluub'
	login_and_read_mail(email,password,u_id=None,mail="gmail")
	read_content_from_mail()
	return render_to_response('data_display/sender_mail.html')


def get_data_save(decoded_data):
	vs_name 						= decoded_data['dh_vname']
	voy_no 							= decoded_data['dh_voy_num']
	voyage      					= models.Voyage.objects.filter(ship__ship_name=vs_name,voyage_no=voy_no).order_by('-id').first()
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
		deck_wet  					= decoded_data['deck_wet']
		dht_remarks  				= decoded_data['dht_remarks']
		deck_cond  					= decoded_data['deck_cond']
		port_eta_date   			= decoded_data['dht_port_eta_date']
		dht_lat  					= decoded_data['dht_lat']
		dht_lon  					= decoded_data['dht_lon']
		fo_rob  					= decoded_data['fo_rob']
		dck_steam_press 			= decoded_data['deck_steam_press']
		boil_non_cargo  			= decoded_data['boil_non_cargo']
		dh_time  					= decoded_data['dh_time']
		port_etd_date   			= decoded_data['dht_port_etd_date']
		dht_air_temp    			= decoded_data['dht_air_temp']
		dht_wind_force  			= decoded_data['dht_wind_force']
		dh_date  					= decoded_data['dh_date']
		dht_eta_time  				= decoded_data['dht_eta_time']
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

		dht_ID = models.DHT_head.objects.filter(voyage_id=voyage_id,date=dht_date).first()
		if dht_ID==None:
			dht_ID  = models.DHT_head()
			msg = 'ok'
		else:
			dht_ID = models.DHT_head.objects.filter(voyage_id=voyage_id,date=dht_date).first()
			msg = 'already'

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

		dht_ID.voyage_id 						= int(voyage_id)
		dht_ID.date 							= str(dht_date)
		dht_ID.boiler_cargo_heating_foc 		= fo_cons
		dht_ID.boiler_non_cargo_heating_foc 	= boil_non_cargo
		dht_ID.foc_me_aux 						= me_ae_cons
		dht_ID.fo_rob 							= fo_rob
		try:
			dht_ID.steam_pressure_dm 			= float(dck_steam_press)
		except:
			dht_ID.steam_pressure_dm 			= 0.0

		dht_ID.condensate_temp_dm 				= deck_cond
		dht_ID.steam_temp_dm 					= deck_steam
		dht_ID.port_next 						= dht_next_port
		dht_ID.eta_next_port 					= str(dht_port_dates)

		try:
		 	dht_ID.heating_hours 				= float(carg_heat)
		except:
			dht_ID.heating_hours 				= 0.0


		dht_ID.air_temp 						= dht_air_temp
		dht_ID.sea_temp 						= dht_sea_temp
		dht_ID.wind_force 						= dht_wind_force
		dht_ID.deck_wetness 					= deck_wet
		dht_ID.wind_direction 					= dht_wind_dir
		try:
			dht_ID.lat 							= (dht_lon)
		except:
			dht_ID.lat 			 				= None

		try:
			dht_ID.lon 							= (dht_lat)
		except:
			dht_ID.lon 							= None

		try:
			dht_ID.vessel_speed 				= float(avg_vess_speed)
		except:
			dht_ID.vessel_speed 				= 0

		dht_ID.ch_FO 							= cargo_hsfox
		dht_ID.ch_LSFO 							= cargo_lsfox
		dht_ID.ch_MGO 							= cargo_mgox
		dht_ID.ch_LSMGO 						= cargo_lsmgox
		dht_ID.ch_vlsfo 						= cargo_vlsfox
		dht_ID.ch_ulsfo 						= cargo_ulsfox
		dht_ID.ch_total_consumption 			= fo_cons
		try:
			dht_ID.eta_next_port 				= str(dht_port_dates)
		except:
			dht_ID.eta_next_port  				= None
		try:
			dht_ID.eta_next_port_txt 			= str(dht_port_dates)
		except:
			dht_ID.eta_next_port_txt 			= None
		dht_ID.remark 							= str(dht_remarks)
		dht_ID.power_FO 						= power_hsfo
		dht_ID.power_MGO 						= power_mgo
		dht_ID.power_LSMGO 						= power_lsmgo
		#dht_ID.power_LSMDO 					= power_lsmdo
		dht_ID.power_LSFO 						= power_lsfo
		dht_ID.power_vlsfo 						= power_vlsfo
		dht_ID.power_ulsfo 						= power_ulsfo
		dht_ID.idl 							    = 0
		dht_ID.blank_dht 					    = None

		try:
		 	power_total_consumption  = float(power_hsfo) + float(power_mgo) + float(power_lsmgo) + float(power_lsmdo) + float(power_lsfo) + float(power_vlsfo) + float(power_ulsfo)
		except:
			power_total_consumption  = 0.0

		dht_ID.power_total_consumption 	 = power_total_consumption
		dht_ID.save()

		check_dht_rob = models.DHT_ROBS.objects.filter(dht_id=dht_ID.id).count()
		if check_dht_rob>0:
		 	dht_rob = models.DHT_ROBS.objects.filter(dht_id=dht_ID.id).first()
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

		dht_rob.cargo_hsfo    = cargo_hsfox #hsfo_cargo
		dht_rob.cargo_lsfo    = cargo_lsfox #lsfo_cargo
		dht_rob.cargo_lsmgo   = cargo_lsmgox #lsmgo_cargo
		dht_rob.cargo_mgo     = cargo_mgox #mgo_cargo
		dht_rob.cargo_mdo     = 0.0 #lsmdo_me #lsmdo_cargo
		dht_rob.cargo_vlsfo   = cargo_vlsfox #vlsfo_cargo
		dht_rob.cargo_ulsfo   = cargo_ulsfox #ulsfo_cargo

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
		dht_rob.dht_id 				 = dht_ID.id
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


					check_tank_wise = models.DHT_tank_wise.objects.filter(dht_head_id=dht_ID.id,tank_id=tankID).count()
					if check_tank_wise>0:
						t = models.DHT_tank_wise.objects.filter(dht_head_id=dht_ID.id,tank_id=tankID).first()
					else:
						t = models.DHT_tank_wise()

					rt1 = rem_top
					rt2 = rem_mid
					rt3 = rem_bottom
					mt1 = man_top
					mt2 = man_mid
					mt3 = man_bottom
					sum_of_temp = float(rt1)+float(rt2)+float(rt3)+float(mt1)+float(mt2)+float(mt3)
					a 			= [float(rt1),float(rt2),float(rt3),float(mt1),float(mt2),float(mt3)]
					avg_length	= [i for i in a if i !=0]
					avg 		= len(avg_length)
					avg_temp 	= float(sum_of_temp)/int(avg)

					t.tank_id   	  = tankID
					t.quantity  	  = quantity
					t.cargo_id 		  = car_id.id
					t.rt_top    	  = float(rem_top)
					t.rt_middle 	  = float(rem_mid)
					t.rt_bottom 	  = float(rem_bottom)
					t.mn_top    	  = float(man_top)
					t.mn_middle 	  = float(man_mid)
					t.mn_bottom 	  = float(man_bottom)
					t.condensate_temp = float(cond_temp)
					t.dht_head_id     = int(dht_ID.id)
					t.apportionment   = 1
					t.raise_temp 	  = None
					t.remote 		  = 0
					t.manual 		  = 0
					t.avg_temp 		  = avg_temp
					t.save()

	if voyage!=None:
		voyage_id = voyage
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