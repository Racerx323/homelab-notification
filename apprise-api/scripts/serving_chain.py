"""Prepare a public serving chain. Never import trust from the supplier."""

import ssl

from cryptography import x509
from cryptography.hazmat.primitives.serialization import Encoding


def serving_chain(leaf, bundle):
    """Return ordered PEM for the existing leaf and all supplied intermediates."""
    current = x509.load_pem_x509_certificate(leaf)
    pending = [x509.load_pem_x509_certificate(block) for block in bundle]
    if not pending or len(set([current, *pending])) != len(pending) + 1:
        raise ValueError("empty or duplicate chain")
    result = [current]
    while pending:
        issuers = [cert for cert in pending if cert.subject == current.issuer]
        if len(issuers) != 1:
            raise ValueError("ambiguous or disconnected issuer")
        issuer = issuers[0]
        current.verify_directly_issued_by(issuer)
        pending.remove(issuer)
        if issuer.subject == issuer.issuer:
            issuer.verify_directly_issued_by(issuer)
            anchors = ssl.create_default_context().get_ca_certs(binary_form=True)
            if pending or issuer.public_bytes(Encoding.DER) not in anchors:
                raise ValueError("unexpected or untrusted root")
            break
        result.append(issuer)
        current = issuer
    return b"".join(cert.public_bytes(Encoding.PEM) for cert in result)
