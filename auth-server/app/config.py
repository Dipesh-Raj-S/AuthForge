from pydantic_settings import BaseSettings,SettingsConfigDict

class Settings(BaseSettings):
    app_name:str="AuthForge"
    app_version:str="1.0.0"
    debug:bool=False
    database_url:str
    session_secret:str #Secret used to sign session cookies
    session_https_only:bool =False #Whether cookies require HTTPS
    session_max_age:int=1800    #Session lifetime in seconds (30 minutes)


    model_config=SettingsConfigDict(env_file=".env",env_file_encoding="utf-8",extra="ignore")

settings=Settings()