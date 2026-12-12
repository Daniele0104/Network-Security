import struct
import uuid
from scapy.all import rdpcap
from scapy.layers.bluetooth import ATT_Hdr
from scapy.layers.bluetooth4LE import BTLE

# capture already filtered on the ENV-MeetingRoom connection
PCAP = "capture-7_lab4_1_filt.pcap"
# access address of that connection
AA = 0x2AB08576
# uuid of Log Data, little-endian
UUID_LE = uuid.UUID("6e400001-b5a3-f393-e0a9-e50e24dc4179").bytes[::-1]

handle = None  # value handle of Log Data
chunks = {}  # text by sequence number

# only the ATT packets of the connection
for pkt in rdpcap(PCAP):
  if pkt.haslayer(BTLE) and pkt[BTLE].access_addr == AA and pkt.haslayer(ATT_Hdr):
    att = pkt[ATT_Hdr]
    raw = bytes(att.payload)

    # read by type response: find the handle of the uuid
    if att.opcode == 0x09 and len(raw) >= 1 and raw[0] == 21:
      for i in range(1, len(raw), 21):
        entry = raw[i : i + 21]
        if len(entry) == 21 and entry[5:21] == UUID_LE:
          handle = struct.unpack("<H", entry[3:5])[0]

    # notification: handle + sequence number + text
    elif att.opcode == 0x1B and handle is not None:
      h = struct.unpack("<H", raw[:2])[0]
      if h == handle:
        seq = struct.unpack("<H", raw[2:4])[0]
        chunks[seq] = raw[4:].decode("utf-8", errors="replace")

# join the pieces in sequence order
print("".join(chunks[k] for k in sorted(chunks)))
