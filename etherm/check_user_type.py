from hb import models
from django.contrib.auth.models import AnonymousUser
def check_valid(user):	
	try:		
		login = models.Users.objects.filter(user=user).first()		
		if login.user_type=='super_admin' or login.user_type=='account':
			return True
		elif AnonymousUser:
			return False
		else:
			return False
	except:
		return False