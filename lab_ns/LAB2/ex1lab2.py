import re
import subprocess

PCAP = "capture-7_lab2_1.pcap"

# syn fingerprint of the admin's pc, found by following the tcp stream
# of the POST http request and looking at the SYN packet
SYN = ("tcp.flags.syn==1 && tcp.flags.ack==0 && ip.ttl==63 && "
       "tcp.window_size_value==65535 && tcp.options.mss_val==1400 && "
       "tcp.options.wscale.shift==9 && tcp.options.timestamp.tsval>800000000")

data = open(PCAP, "rb").read()

# streams that match the fingerprint
out = subprocess.run(
    ["tshark", "-r", "-", "-Y", SYN, "-T", "fields", "-e", "tcp.stream"],
    input=data, capture_output=True,
).stdout
streams = sorted(set(out.decode().split()), key=int)

# http request lines of only those streams
stream_filter = " or ".join(f"tcp.stream=={s}" for s in streams)
out = subprocess.run(
    ["tshark", "-r", "-", "-Y", stream_filter, "-T", "fields",
     "-e", "http.request.line"],
    input=data, capture_output=True,
).stdout

# pieces deduplicated and sorted by n
pieces = sorted(
    {(int(n), h) for n, h in re.findall(r"X-Trace:\s*(\d+)-([0-9a-f]+)", out.decode())}
)

print(f"netsec{{{''.join(h for _, h in pieces)}}}")
