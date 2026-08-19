class ApiError(Exception):                      #represents the errors returns by the API
    def __init__(self, message:str, status_code:int|None, detail:str|None=None):
        super().__init__(message)
        self.message = message
        self.status_code = status_code
        self.detail = detail

class AuthenticationError(ApiError):            #raised when auth token is invalid
    def __init__(self, message:str="Your session has expired"):
        super().__init__(message, status_code=401)

class ValidationError(ApiError):                #raised when invalid data is sent to api
    def __init__(self, message:str, detail:None):
        super().__init__(message=message, status_code=422, detail=detail)