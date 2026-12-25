# Python-Based Network Monitoring & Troubleshooting Prototype

Checks DNS, ping and TCP ports, suggests a likely cause and saves a CSV report.

**Tech:** Python, Nmap, Wireshark, TCP/IP

## Run
```bash
sudo apt install nmap iputils-ping
pip install -r requirements.txt
python netcheck.py google.com 127.0.0.1 --ports 53,80,443
pytest
```
Lab exercises: `docs/wireshark_nmap_lab.md`
