from pydantic_settings import BaseSettings , SettingsConfigDict

class Settings(BaseSettings) : 
    model_config = SettingsConfigDict(env_file="/var/www/html/DBMS/.env", extra="ignore")
    database_url : str 
    app_name : str = "Digital Banking Management System"
    

settings = Settings()