import mysql.connector

#database connection details
def get_database_connection():

    connection = mysql.connector.connect(

        host ="gateway01.ap-southeast-1.prod.aws.tidbcloud.com",
        user ="caLD79GXoAgbtTB.root",
        password ="3bOLLbGPWQr2mC6l",
        database ="student_task_manager",
        port = 4000
    )
    return connection