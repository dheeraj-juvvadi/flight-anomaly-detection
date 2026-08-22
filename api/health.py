def app(environ, start_response):
    start_response("200 OK", [("Content-Type", "application/json")])
    return [b'{"ok":true}']


def handler(_request):
    return ('{"ok":true}', 200, {"Content-Type": "application/json"})
