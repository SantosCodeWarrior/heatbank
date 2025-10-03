import MySQLdb

def get_connection():
	conn = MySQLdb.connect (host = "localhost",
        user = "root",
        passwd = "blue@1234",
        db = "heatsolc")
	return conn