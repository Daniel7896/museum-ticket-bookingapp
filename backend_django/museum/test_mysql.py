import pymysql
try:
    connection = pymysql.connect(
        host='localhost',
        port=3307,
        user='root',
        password='Daniel@123',
        database='django_db'
    )
    print("✅ Success! MySQL connection works on port 3307.")
    connection.close()
except Exception as e:
    print(f"❌ Failed to connect: {e}\n")
    print("Common fixes:")
    print("- Check if MySQL is running")
    print("- Verify port 3307 is correct (not 3306)")
    print("- Confirm password is 'Daniel@123'")