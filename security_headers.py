from starlette.responses import Response


SECURITY_HEADERS = {
    "Cache-Control": "no-store",

    "X-Content-Type-Options": "nosniff",

    "X-Frame-Options": "DENY",

    "Content-Security-Policy": "frame-ancestors 'none'",

    "Referrer-Policy": "no-referrer"
}


def apply_security_headers(response: Response) -> Response:

    for name, value in SECURITY_HEADERS.items():

        response.headers[name] = value

    return response
