import configparser
import os

config_path = os.path.dirname(os.path.dirname(os.path.abspath(__file__))) + "/Configurations/config.ini"
config = configparser.RawConfigParser()
config.read(config_path)

class ReadConfig:
    @staticmethod
    def getApplicationURL():
        url = config.get('common info', 'baseURL')
        return url

    @staticmethod
    def getUsername():
        username = config.get('common info', 'username')
        return username

    @staticmethod
    def getPassword():
        password = config.get('common info', 'password')
        return password
