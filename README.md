# Network Security & Firewall Configuration Lab

A simulated network with 22 end devices across 3 departments and a server segment.

## Technologies
Cisco Packet Tracer, pfSense, TCP/IP, VLANs, ACLs

## Security Policy
- IT can reach all segments
- HR and Finance cannot reach each other or start connections to IT
- HR and Finance can access only HTTP on the server

## Files
- `configs/`: switch and router commands
- `docs/build_guide.md`: Packet Tracer setup
- `docs/pfsense_guide.md`: pfSense setup
- `docs/test_cases.md`: 13 test cases
