from urllib.parse import urlencode

import urllib3

from ..generated.swagger_client.rest import RESTClientObject, RESTResponse, ApiException


def _get_timeout(request_timeout) -> urllib3.Timeout | None:
    if isinstance(request_timeout, int) and request_timeout:
        return urllib3.Timeout(total=request_timeout)
    if isinstance(request_timeout, tuple) and len(request_timeout) == 2:
        return urllib3.Timeout(connect=request_timeout[0], read=request_timeout[1])
    return None


class BinaryRESTClientObject(RESTClientObject):
    """REST client that also supports raw binary (bytes) request bodies.

    The generated swagger client can send a non-JSON body (e.g., `application/octet-stream`) only when it is
    a `str`, so binary data (e.g., chunks of uploaded files) could not be sent without corrupting them.
    This subclass sends `bytes` bodies as they are and delegates all other requests to the generated client.
    """

    def request(self, method, url, query_params=None, headers=None,
                body=None, post_params=None, _preload_content=True,
                _request_timeout=None):
        if not isinstance(body, (bytes, bytearray)):
            return super().request(method, url, query_params=query_params, headers=headers, body=body,
                                   post_params=post_params, _preload_content=_preload_content,
                                   _request_timeout=_request_timeout)

        method = method.upper()
        if method not in ['POST', 'PUT', 'PATCH', 'OPTIONS', 'DELETE']:
            raise ValueError(f"A binary body cannot be sent with a {method} request.")
        if post_params:
            raise ValueError("body parameter cannot be used with post_params parameter.")

        headers = dict(headers or {})
        headers.setdefault('Content-Type', 'application/octet-stream')

        if query_params:
            url += '?' + urlencode(query_params)

        try:
            r = self.pool_manager.request(method, url, body=bytes(body), preload_content=_preload_content,
                                          timeout=_get_timeout(_request_timeout), headers=headers)
        except urllib3.exceptions.SSLError as e:
            raise ApiException(status=0, reason=f"{type(e).__name__}\n{e}")

        if _preload_content:
            r = RESTResponse(r)

        if not 200 <= r.status <= 299:
            raise ApiException(http_resp=r)

        return r
