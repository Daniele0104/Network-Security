# Development

Filter on 'c6e77c.syncbridge.example's' connection

- 'tls.handshake.extensions_server_name contains syncbridge.example'

TLS section of the packet, I read the client’s JA4 fingerprint

- 'tls.handshake.ja4==t13d1516h2_8daaf6152771_9829734ff3cf'

Result: 8 packets, I took the first label of the SNI (six hex digits) and joined the eight labels into a 48-hex-digit token and submitted it as the flag netsec
