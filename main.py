import requests
from requests.exceptions import (
    MissingSchema,
    InvalidSchema,
    InvalidURL,
    HTTPError
)

import json
from http import HTTPStatus
from urllib.parse import urlparse
from typing import Union

def pretty_print(data: dict) -> None:
    print(json.dumps(data, indent=4))

API_READ_ACCESS_TOKEN = "eyJhbGciOiJIUzI1NiJ9.eyJhdWQiOiJlM2ViZjZlN2FlZDdlMThjM2MyMDQ0MjhmM2UzNmM0NyIsIm5iZiI6MTc3Njk1NDYyMS42ODIsInN1YiI6IjY5ZWEyY2ZkZjY0NjE2ZGNmZmJiMWU4ZSIsInNjb3BlcyI6WyJhcGlfcmVhZCJdLCJ2ZXJzaW9uIjoxfQ.u0o8RPdLLWR_gAJAEj1njPBGEXE0tZDfVnY6vF8QvZk"

API_KEY = "e3ebf6e7aed7e18c3c204428f3e36c47"


response = requests.get("https://bobsburgers-api.herokuapp.com/burgerOfTheDy/1")


# print(response)
# print(response.status_code)
# print(type(response.text))
# pretty_print(json.loads(response.text))



class CLIError(Exception):
    def __init__(self, message: str):
        self.message = message
        super().__init__(message)


class BadInputError(CLIError):
    def __init__(self, message: str):
        super().__init__(message)


class NetworkError(CLIError):
    def __init__(self, message: str):
        super().__init__(message)


class APIError(CLIError):
    def __init__(self, message: str, status_code: Union[HTTPStatus, None] = None):
        self.status_code = status_code
        super().__init__(message)



def validate_url_format(url: str):
    if not isinstance(url, str) or not url.strip():
        raise BadInputError("URL must be a non-empty string.")
    
    parsed = urlparse(url)

    if parsed.scheme not in ("http", "https"):
        raise BadInputError(f"Unsupported schema {parsed.scheme}. Must be http or https.")
    
    if not parsed.netloc:
        raise BadInputError("URL has not hostname.")


def handle_http_error(exc: HTTPError) -> None:
    response = exc.response
    status_code = response.status_code

    if status_code == HTTPStatus.BAD_REQUEST:
        try:
            detail = response.json()
            raise APIError(f"Bad request:\n {json.dumps(detail, indent=4)}", HTTPStatus.BAD_REQUEST)
        except ValueError:
            detail = response.text
        raise APIError(f"Bad request: {detail}", HTTPStatus.BAD_REQUEST)
    elif status_code == HTTPStatus.UNAUTHORIZED:
        raise APIError("Una uthorized. Missing creds.", HTTPStatus.UNAUTHORIZED)
    elif status_code == HTTPStatus.FORBIDDEN:
        raise APIError("Forbidden. Insufficient scope.", HTTPStatus.FORBIDDEN)
    elif status_code == HTTPStatus.NOT_FOUND:
        raise APIError(f"Resource not found: {response.url}", HTTPStatus.NOT_FOUND)
    elif status_code == HTTPStatus.UNPROCESSABLE_ENTITY:
        try:
            detail = response.json()
            raise APIError(f"Validation Error:\n {json.dumps(detail, indent=4)}", HTTPStatus.UNPROCESSABLE_ENTITY)
        except ValueError:
            detail = response.text
        raise APIError(f"Validation Error: {detail}", HTTPStatus.UNPROCESSABLE_ENTITY)
    elif status_code == HTTPStatus.INTERNAL_SERVER_ERROR:
        raise APIError("Server error. Not your fault.", HTTPStatus.INTERNAL_SERVER_ERROR)
    else:
        raise APIError(f"Unexcepted HTTP error: {status_code}")


def make_request(url: str, **kwargs) -> requests.Response:
    try:
        response = requests.get(url, timeout=(5, 30), **kwargs)
        response.raise_for_status()
        return response

    except MissingSchema as exc:
        raise BadInputError(f"No schema in URL: {exc}")
    except InvalidSchema as exc:
        raise BadInputError(f"Invalid schema in URL: {exc}")
    except InvalidURL as exc:
        raise BadInputError(f"Invalid URL: {exc}")
    

    except HTTPError as exc:
        handle_http_error(exc)
    





try:
    response = make_request("https://bobsurgers-api.herokuapp.com/burgerOfTheDay/1")
    print(response)
    print(response.status_code)
    print(type(response.text))
    pretty_print(json.loads(response.text))
except BadInputError as exc:
    print(f"[Bad Input Error]: {exc}")
except APIError as exc:
    print(f"[API Error]: [{exc.status_code}] {exc}")

