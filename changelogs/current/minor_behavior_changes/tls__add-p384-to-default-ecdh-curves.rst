Added ``P-384`` to the default ECDH curves for both upstream and downstream TLS connections
(including FIPS builds), as the least preferred curve. A TLS 1.2 client that uses the default curves
now accepts a server certificate with an ECDSA P-384 key, and a peer that only offers P-384, such as
one restricted to the CNSA suite (RFC 9151), can now negotiate a key exchange. This can be reverted
by setting the runtime guard ``envoy.reloadable_features.p384_default_ecdh_curves`` to ``false``.
