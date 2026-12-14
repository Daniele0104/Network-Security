# Development

To decrypt the Wi-Fi traffic, I first converted the capture into a 'hashcat' input:

- 'hcxpcapngtool -o capture.22000 capture-7.pcap'

Since the passphrase followed a predictable pattern, I ran a mask attack:

- hashcat -m 22000 -a 3 capture.22000 'Acme?d?d?d?d?d?d'

This recovered two candidate passphrases for the SSID Acme-WiFi. 

I then loaded these keys in Wireshark via Preferences → Protocols → IEEE 802.11 → Decryption keys using the format 'wpa-pwd, passphrase:SSID' to decrypt the protected frames.

- Correct Key: 'wpa-pwd, Acme676196:Acme-WiFi'

Finally, filtering the decrypted traffic with 'http.request' exposed the flag.
