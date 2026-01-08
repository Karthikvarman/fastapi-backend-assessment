class ExternalAPIException(Exception):
    def __init__(self, detail: str, status_code: int = 502):
        self.detail = detail
        self.status_code = status_code

class RepoNotFoundException(Exception):
    def __init__(self, detail: str = "Repository not found"):
        self.detail = detail
