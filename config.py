class Config:
    # Replace with YOUR MySQL password
    SQLALCHEMY_DATABASE_URI = 'mysql+pymysql://root:admin%40123@localhost:3306/restaurant_system'
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    SECRET_KEY = 'your-secret-key-change-this'