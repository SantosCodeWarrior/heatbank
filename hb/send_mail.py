from django.core.mail import EmailMultiAlternatives
from django.conf import settings
from django.template.loader import get_template
from django.template import Context
import json
import dateutil.parser
import datetime
from email.MIMEImage import MIMEImage
import json
import unicodedata
from hb import models 

email_text = {
    "Port":{"subject":"Entered Wrong Port/Port not available in DB","text_1":"Wrong Port received by the Mirror. Below are the details for the subjected Vessel."},
    "Ship":{"subject":"Entered Wrong Ship/Ship not available in DB","text_1":"Wrong Ship received by the Mirror. Below are the details for the subjected Vessel."},
    }
report_type_based_mapping = {
    "Bunkering" :   {"date":"bunk_etd","vessel_name":"bunk_vessel_name"},
    "Delay"     :   {"date":"delay_start","vessel_name":"vess_name"},
    "SOF"       :   {"date":"port_etd_date","vessel_name":"sof_vname"},
    "Noon"      :   {"date":"date","vessel_name":"vessel"},
    "bl_info"   :   {"date":"bl_date","vessel_name":"bl_vess_name"},
    "cargo_handling"    :   {"date":"port_date","vessel_name":"vessel_name"}
}
def send_email(decoded_data,email_type=None,u_id=None): #1st
    # decoded_data = json.loads(decoded_data)
    if u_id == "!required":
        return
    mec =None
    if u_id is not None and "_" in u_id:
        mec = u_id.split("_")[1]
        u_id = u_id.split("_")[0]
    if decoded_data is not None and "report_type" in decoded_data:
        if decoded_data['report_type'] in report_type_based_mapping:
            tagging = report_type_based_mapping[decoded_data['report_type']]
            rep_type = decoded_data['report_type']
        else:
            tagging = report_type_based_mapping["Noon"]
            rep_type = decoded_data["offline_rep_type"].upper()
    else:
        tagging = report_type_based_mapping["Noon"]
        rep_type = decoded_data["offline_rep_type"].upper()
    if tagging["vessel_name"] not in decoded_data:
        vessel_name = decoded_data['vessel_name']
    else:
        vessel_name = decoded_data[tagging["vessel_name"]]
    if not isinstance(vessel_name,str) and not isinstance(vessel_name,unicode):
        vessel_name = vessel_name.ship_name
    rep_date = decoded_data[tagging["date"]]
    try:
        if "datetime.datetime" not in str(type(rep_date)):
            rep_date = dateutil.parser.parse(rep_date)
        rep_date = rep_date.strftime("%d %b %Y %H:%M")
    except:
        rep_date = str(rep_date)
    subject,from_email,to = 'hello','santosh@bwesglobal.com',["santosh@bwesglobal.com"]
    if u_id is None:
        u_id=""
    plaint      =   get_template("mail/announce.txt")
    htmlt       =   get_template("mail/announce.html")
    if email_type is not None:
        subject     =    email_text[email_type]["subject"]
        d           =    Context({'text':email_text[email_type]["text_1"],"vessel_name":vessel_name,"report_date":rep_date,"report_type":rep_type,"error":email_type})
        msg_img     =    None
    else:
        # right_img_path = settings.PYTH_DIR+"bossv2/vast/static/images/icon-right.png"
        #Below line is for testing purposes in Local Machine
        # right_img_path = settings.PYTH_DIR+"/vast/static/images/icon-right.png"
        subject     =    vessel_name+ " "+rep_date+" "+ rep_type +' Report Successfully submitted'
        msg         =    {'text':"MIRROR report ("+u_id+")  with below details are submitted successfully in BOSS System.","vessel_name":vessel_name,"report_date":rep_date,"report_type":rep_type,"error":email_type}
        if mec is not None:
            msg = {'text':"MIRROR report ("+u_id+")  with below details are submitted successfully in BOSS System using MIRROR ERROR CORRECTION.","vessel_name":vessel_name,"report_date":rep_date,"report_type":rep_type,"error":email_type}
        mail = models.mirror_mail.objects.filter(u_id = u_id).first()
        if mail is None:
            mail = models.mirror_mail()
        mail.u_id = u_id
        mail.mail_content = json.dumps(msg)
        mail.save()
        # d           =    Context(msg)
        # fp = open(right_img_path,'rb')
        # msg_img     =   MIMEImage(fp.read())
        # fp.close()
        # msg_img.add_header('Content-ID', '<{}>'.format('icon-right.png'))
    # text_content = plaint.render(d)
    # html_content = htmlt.render(d)
    # msg = EmailMultiAlternatives(subject, text_content, from_email, to)
    # if msg_img is not None:
    #     msg.attach(msg_img)
    # msg.attach_alternative(html_content, "text/html")
    # msg.send()
       


def send_error_mail(u_id,email_t,exception_msg=None): #2nd
    error_txt = {
        "login_error": {"text":"Unable to Login to the incoming mail server of santosh@bwesglobal.com. Kindly contact IT Administrator for further debugging.","subject":"MIRROR Mail Server login Error","database_text":"Login Error"},
        "mail_process_error": {"text": "Unable to Process and submit the data into DB for the Email with below UID :", "subject": "MIRROR DB submission Error", "database_text": "Mail Process Error"},
        "stale_noon": {"text": "Report of very old date was detected and not submitted , Please Check using UID : ", "subject": "MIRROR DB submission Error", "database_text": "Report very old not submmited"}
    }
    subject,from_email,to = error_txt[email_t]["subject"],'santosh@bwesglobal.com',["santosh@bwesglobal.com"]
    plaint = get_template("mail/error.txt")
    htmlt  = get_template("mail/error.html")
    error_content = None
    if exception_msg is not None:
        error_content = {'u_id':u_id,'text':exception_msg.message, 'error':True}
        # d = Context({'error_text':error_txt[email_t]["text"],'u_id':u_id,'exception_msg':exception_msg})
    else:
        error_content ={'u_id':u_id,'text':error_txt[email_t]["database_text"], 'error':True}
        # d = Context({'error_text':error_txt[email_t]["text"],'u_id':u_id})
    # error_img_path = settings.PYTH_DIR+"bossv2/vast/static/images/icon-wrong.png"
    # text_content = plaint.render(d)
    # html_content = htmlt.render(d)
    # msg = EmailMultiAlternatives(subject, text_content, from_email, to)
    # msg.attach_alternative(html_content, "text/html")
    # fp = open(error_img_path,'rb')
    # msg_img     =   MIMEImage(fp.read())
    # fp.close()
    # msg_img.add_header('Content-ID', '<{}>'.format('icon-wrong.png'))
    # msg.attach(msg_img)
    # msg.send()
    mail = models.mirror_mail.objects.filter(u_id=u_id).first()
    if mail is None:
        mail = models.mirror_mail()
    mail.u_id = u_id
    mail.mail_content = json.dumps(error_content)
    mail.save()

def send_visualize_error(data,error_type):
    subj_dict = {"visualize_error":"Error Occured while Visualizing Vessel","live_status_api_error":"Error Occured while Updating Live Status"}
    subj = subj_dict[error_type]
    subject,from_email,to = subj,'santosh@bwesglobal.com',["santosh@bwesglobal.com","santosh@bwesglobal.com","santosh@bwesglobal.com"]
    plaint = get_template("mail/error.txt")
    htmlt  = get_template("mail/visualize_error.html")
    error_dict = {"visualize_error":"These were the vessels which raised error while Visualizing them :","live_status_api_error": "These were the vessels which raised error while updating their live status in database :"}
    error_txt = error_dict[error_type]

    vessels = json.loads(data)
    d = Context({'error_text':error_txt,'vessels':vessels})
    error_img_path = ''
    text_content = plaint.render(d)
    html_content = htmlt.render(d)
    settings.EMAIL_HOST_USER="santosh@bwesglobal.com" 
    settings.EMAIL_HOST_PASSWORD=settings.PWD_AKS_EMAIL
    msg = EmailMultiAlternatives(subject, text_content, from_email, to)
    msg.attach_alternative(html_content, "text/html")
    msg.send()

def send_mirror_variance(disc_dict,mirror_data):
    vessel = mirror_data['vessel']
    mirror_rep = mirror_data['mirror_rep']
    subj = "Discrepancy found in "+vessel.ship_name+"'s "+mirror_rep.offline_rep_type.upper()+" dated "+mirror_rep['date'].strftime("%d %b %Y %H:%M")
    subject,from_email,to = subj,'santosh@bwesglobal.com',settings.MIR_DISC_AUTO_MAIL_ADD
    plaint = get_template("mail/error.txt")
    htmlt  = get_template("mail/mirror_discrepancy.html")

    d = Context({'disc_dict':disc_dict,'vessel':vessel})
    # error_img_path = settings.PYTH_DIR+"/vast/static/images/icon-wrong.png"
    settings.EMAIL_HOST_USER="santosh@bwesglobal.com" 
    settings.EMAIL_HOST_PASSWORD=settings.PWD_AKS_EMAIL
    text_content = plaint.render(d)
    html_content = htmlt.render(d)
    msg = EmailMultiAlternatives(subject, text_content, from_email, to)
    msg.attach_alternative(html_content, "text/html")
    msg.send()

def send_validate_error(voyage,mirror_rep,error):
    if isinstance(mirror_rep.date, unicode):    
        mirror_rep.date = ""
    else:
        mirror_rep.date = mirror_rep.date.strftime("%d %b %Y %H:%M")
    subj = "Error Occured while validating "+mirror_rep.vessel.ship_name+"'s Noon dated "+mirror_rep.date
    subject,from_email,to = subj,'santosh@bwesglobal.com',settings.MIR_DISC_ERROR_MAIL_ADD

    plaint = get_template("mail/error.txt")
    htmlt  = get_template("mail/mirror_validation_error.html")
    settings.EMAIL_HOST_USER="santosh@bwesglobal.com" 
    settings.EMAIL_HOST_PASSWORD=settings.PWD_AKS_EMAIL
    d = Context({'voyage':voyage,'mirror_rep':mirror_rep,'error':error})

    text_content = plaint.render(d)
    html_content = htmlt.render(d)
    msg = EmailMultiAlternatives(subject, text_content, from_email, to)
    msg.attach_alternative(html_content, "text/html")
    msg.send()
      

