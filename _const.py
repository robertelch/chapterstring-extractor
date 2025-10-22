class NotWanted:
    def __bool__(self):
        return False

    def __init__(self):
        self.content = None

    def __repr__(self):
        return "UNREQUESTED"


NOT_WANTED = NotWanted()