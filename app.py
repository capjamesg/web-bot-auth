from http_message_signatures import (
    HTTPMessageSigner,
    HTTPMessageVerifier,
    HTTPSignatureKeyResolver,
    algorithms,
)
import requests
import base64
import random
import datetime


class MyHTTPSignatureKeyResolver(HTTPSignatureKeyResolver):
    def resolve_public_key(self, key_id: str):
        with open("YOUR_PUBLIC_KEY.pem", "rb") as f:
            return f.read()

    def resolve_private_key(self, key_id: str):
        with open("YOUR_PRIVATE_KEY.pem", "rb") as f:
            return f.read()


request = requests.Request("GET", "https://crawltest.com/cdn-cgi/web-bot-auth")
request = request.prepare()

request.headers["Signature-Agent"] = "YOUR_SIGNATURE_AGENT"
key_id = "YOUR_KEY_ID"

signer = HTTPMessageSigner(
    signature_algorithm=algorithms.ED25519, key_resolver=MyHTTPSignatureKeyResolver()
)
signer.sign(
    request,
    key_id=key_id,
    nonce=base64.b64encode(random.randbytes(32)).decode(),
    expires=datetime.datetime.now(datetime.UTC) + datetime.timedelta(seconds=10),
    tag="web-bot-auth",
    covered_component_ids=("@authority", "signature-agent")
)

verifier = HTTPMessageVerifier(
    signature_algorithm=algorithms.ED25519, key_resolver=MyHTTPSignatureKeyResolver()
)
response = requests.Session().send(request)
print(response.status_code, response.text)
