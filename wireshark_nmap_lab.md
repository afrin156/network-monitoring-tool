# Wireshark and Nmap exercises
Use only your own computer and network. Record what you actually observe.

| Exercise | Steps | Wireshark filter | Observation |
|---|---|---|---|
| Ping | Capture, then `python netcheck.py 8.8.8.8` | `icmp` | |
| DNS | Check `example.com` | `dns` | |
| TCP handshake | Check port 443 | `tcp.port == 443` | |
| Closed port | `python netcheck.py 127.0.0.1 --ports 9999` (capture loopback) | `tcp.flags.reset == 1` | |
| Nmap | `python netcheck.py 127.0.0.1 --ports 22,80,443 --nmap` | `tcp` | |

Add screenshots here. Do not upload capture files, as they can contain private data.
