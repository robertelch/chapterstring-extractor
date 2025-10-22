from .._classes import Token
from .._const import NOT_WANTED

def extracted_to_json(extracted: dict, include_not_wanted: bool = True):
    def get_comp(value):
        if value == NOT_WANTED:
            return "UNREQUESTED"
        elif isinstance(value, Token):
            return value.content
        else:
            return value
        
    return {
        key: value
        for key in ("chapter", "volume", "title")
        if ((value := get_comp(extracted[key])) != NOT_WANTED) or include_not_wanted
    }
