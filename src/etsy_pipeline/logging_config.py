import json, logging
class JsonFormatter(logging.Formatter):
    def format(self, record: logging.LogRecord)->str:
        return json.dumps({"time":self.formatTime(record),"level":record.levelname,"message":record.getMessage()})
def configure(level:str="INFO")->None:
    handler=logging.StreamHandler(); handler.setFormatter(JsonFormatter())
    logging.basicConfig(level=level,handlers=[handler],force=True)
