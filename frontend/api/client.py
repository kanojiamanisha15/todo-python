#reusable HTTP client
#this ApiClient is application HTTP communication tool

from config.settings import settings
import requests

from utils.errors import AuthenticationError, ValidationError, ApiError


class ApiClient:
    # Centralized HTTP client for communicating with the FastAPI backend.
    def __init__(self):            #automatically calls this function when this class is called
        self.base_url = settings.API_BASE_URL.rstrip("/")
        self.timeout = settings.API_TIMEOUT

    def _build_url(self, endpoint:str)->str:                        #combining api_url with endpoint
        return f"{self.base_url}{endpoint}"

    def _build_headers(self, token:str | None=None)->dict:          #for providing header section by adding bearer
        headers = {"Accept": "application/json"}
        if token:
            headers["Authorization"] = f"Bearer {token}"
        return headers

    def _handle_error(self, response:requests.Response)->None:
        status_code = response.status_code
        if status_code == 401:
            raise AuthenticationError()
        if status_code == 422:
            detail = self._extract_detail(response)
            raise ValidationError(message="Please provide the valid date", detail=detail)
        if status_code == 403:
            detail = self._extract_detail(response)
            raise ApiError(message="You are not authorized", detail=detail)
        if status_code == 404:
            detail = self._extract_detail(response)
            raise ApiError(message="The requested resource was not found", detail=detail)
        if status_code == 400:
            detail = self._extract_detail(response)
            raise ApiError(message=detail if isinstance(detail, str) else "Invalid request", status_code=400, detail=detail)
        if status_code == 500:
            detail = self._extract_detail(response)
            raise ApiError(message=f"Request failed with status code {status_code}", status_code=status_code, detail=detail)

    @staticmethod
    def _extract_detail(response:requests.Response):
        try:
            response_data = response.json()
            return response_data.get("detail")
        except ValueError:
            return None

    def _check_response(self, response:requests.Response)->requests.Response:       #check response
        if response.ok:
            return response
        self._handle_error(response)
        return response

    def get(self, endpoint:str, token:str | None=None, params:dict | None=None):
        url = self._build_url(endpoint)
        try:
            response = requests.get(url, headers=self._build_headers(token), params=params, timeout=self.timeout)
        except requests.Timeout:
            raise ApiError(message="Request timed out")
        except requests.ConnectionError:
            raise ApiError(message="Connection error")
        return self._check_response(response)

    def post(self, endpoint:str, token:str | None=None, json:dict | None=None, data:dict | None=None, files=None):
        url = self._build_url(endpoint)
        try:
            response = requests.post(url, headers=self._build_headers(token), json=json, data=data, files=files, timeout=self.timeout)
        except requests.Timeout:
            raise ApiError(message="Request timed out")
        except requests.ConnectionError:
            raise ApiError(message="Connection error")
        return self._check_response(response)

    def put(self, endpoint:str, token:str | None=None, json:dict | None=None, data:dict | None=None, files:dict | None=None):
        url = self._build_url(endpoint)
        try:
            response = requests.put(url, headers=self._build_headers(token), json=json, data=data, files=files, timeout=self.timeout)
        except requests.Timeout:
            raise ApiError(message="Request timed out")
        except requests.ConnectionError:
            raise ApiError(message="Connection error")
        return self._check_response(response)

    def delete(self, endpoint:str, token:str | None=None):
        url = self._build_url(endpoint)
        try:
            response =  requests.delete(url, headers=self._build_headers(token), timeout=self.timeout)
        except requests.Timeout:
            raise ApiError(message="Request timed out")
        except requests.ConnectionError:
            raise ApiError(message="Connection error")
        return self._check_response(response)

api_client = ApiClient()            #it creates an object/instance of our class