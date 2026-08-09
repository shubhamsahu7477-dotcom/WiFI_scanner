# 📡 WiFi Network Scanner

A Python-based WiFi Network Scanner that discovers active devices on your local network, identifies hostnames, MAC addresses, vendors, device types, and optionally scans common open ports.

## ✨ Features

- 🔍 Scan all active devices on the local network
- 🌐 Automatic network detection
- 💻 Hostname detection
- 🏷️ MAC address lookup
- 🏢 Vendor identification
- 📱 Device type classification
- 🚪 Common port scanning
- 📊 Beautiful terminal output using Rich
- 📄 Export results to JSON
- 📑 Export results to CSV
- ⚡ Multi-threaded scanning for faster performance

## 📦 Requirements

- Python 3.8+
- Windows / Linux / macOS

## 👁️ preview 

<img width="1079" height="860" alt="Image" src="https://github.com/user-attachments/assets/f0076582-1263-4e36-8448-8c8915c27566" />

## 🚀 Installation

Clone the repository

```bash
git clone https://github.com/yourusername/wifi-network-scanner.git
cd wifi-network-scanner
```

Install dependencies

```bash
pip install -r requirements.txt
```

## ▶️ Run

```bash
python wifi_scanner.py
```

## Scan Modes

### 1. Quick Scan
- Detects active devices only.
- Fast scan.

### 2. Full Scan
- Detects devices.
- Scans common ports.
- Identifies services.

### 3. Custom IP
- Scan a specific IP address.

## Export

Results can be exported as:

- JSON
- CSV
- Both

## Example Output

```
IP Address      Hostname        Vendor       Device Type
192.168.1.1     Router          Cisco        Router
192.168.1.5     Laptop          Dell         Windows PC
192.168.1.8     Android         Samsung      Mobile Device
```

## Project Structure

```
wifi-network-scanner/
│
├── wifi_scanner.py
├── requirements.txt
└── README.md
```

## License

MIT License

## Author

Made with ❤️ in Python.
