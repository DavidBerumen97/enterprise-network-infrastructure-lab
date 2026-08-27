import os
import sys
import argparse
import yaml
from netmiko import ConnectHandler
from netmiko.exceptions import NetmikoTimeoutException, NetmikoAuthenticationException

# Paths
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_FILE = os.path.join(BASE_DIR, "data", "devices.yaml")
OUTPUT_DIR = os.path.abspath(os.path.join(BASE_DIR, "..", "configs", "running"))

os.makedirs(OUTPUT_DIR, exist_ok=True)

def load_switches():
    """Load devices from yaml file"""
    if not os.path.exists(DATA_FILE):
        print(f"[✘] ERROR: Not found inventory on {DATA_FILE}")
        sys.exit(1)
    with open(DATA_FILE, "r") as f:
        data = yaml.safe_load(f)
    if not data or "switches" not in data:
        print("[✘] ERROR: YAML file does not have switches.")
        sys.exit(1)
    return data["switches"]

def load_routers():
    """Load devices from yaml file"""
    if not os.path.exists(DATA_FILE):
        print(f"[✘] ERROR: Not found inventory on {DATA_FILE}")
        sys.exit(1)
    with open(DATA_FILE, "r") as f:
        data = yaml.safe_load(f)
    if not data or "routers" not in data:
        print("[✘] ERROR: YAML file does not have routers.")
        sys.exit(1)
    return data["routers"]


def fetch_running_config(device):
    """SSH CONNECTION"""
    name = device["name"]
    ip = device["mgmt_ip"]
    os_type = device["os_type"]

    device_params = {}

    print(f"\n" + "=" * 55)
    print(f" SSH... {name} ({ip})...")
    ENABLE_PASS = "Cisco123!"

    if os_type == "cisco_ios":
        device_params["secret"] = ENABLE_PASS
        SSH_USER = "admin"
        SSH_PASS = "AdminPass123!"
    elif os_type == "fortinet":
        SSH_USER = "admin"
        SSH_PASS = "admin123"


    device_params = {
        "device_type": os_type,
        "host": ip,
        "username": SSH_USER,
        "password": SSH_PASS,
        "timeout": 30,
    }

    try:
        connection = ConnectHandler(**device_params)

        if os_type == "cisco_ios":
            connection.enable()
            cmd = "show running-config"
        elif os_type == "fortinet":
            cmd = "show full-configuration"    

        print(f"Authenticating. Reading {cmd}...")

        
        running_config = connection.send_command(cmd)
        connection.disconnect()

        # Save on local file
        output_file = os.path.join(OUTPUT_DIR, f"{name}_running.cfg")
        with open(output_file, "w") as f:
            f.write(running_config)

        print(f"Configuration {name} save it on:")
        print(f"    -> {output_file}")
        return running_config

    except NetmikoTimeoutException:
        print(f"!!! ERROR: Timeout {name} ({ip}).")
        return None
    except NetmikoAuthenticationException:
        print(f"!!! ERROR: Authentication {name} ({ip}).")
        return None
    except Exception as e:
        print(f"!!! ERROR: Unexpected {name}: {e}")
        return None

def main():
    parser = argparse.ArgumentParser(description="Show running-config on a selected device")
    parser.add_argument("-d", "--device", help="Switch name o 'all'", default=None)
    parser.add_argument("-p", "--print", help="Show config on terminal", action="store_true")
    args = parser.parse_args()

    switches = load_switches()
    valid_names = [sw["name"] for sw in switches]

    routers = load_routers()
    devices = switches + routers
    valid_names += [rtr["name"] for rtr in routers]
    target = args.device

    if not target:
        print("\n" + "=" * 55)
        print(" (RUNNING-CONFIG)")
        print("=" * 55)
        print(f"Devices Avaliable: {', '.join(valid_names)}")
        print("Write 'all' for every device.")
        print("-" * 55)
        target = input("Wich device do you want: ").strip()

    if target.lower() == "all":
        print(f"\n[*] {len(switches)} switches...")
        for sw in switches:
            fetch_running_config(sw)
        for rtr in routers:
            fetch_running_config(rtr)
    else:
        matched = next((dev for dev in devices if dev["name"].lower() == target.lower()), None)
        if matched:
            config = fetch_running_config(matched)
            if config and args.print:
                print("\n" + "-" * 20 + f" [ {matched['name']} RUNNING CONFIG ] " + "-" * 20)
                print(config)
        else:
            print(f"\n!!! ERROR: '{target}' not on inventary.")
            print(f"Valid options: {', '.join(valid_names)}")
            sys.exit(1)

    print("\n !!!Process Complete.")

if __name__ == "__main__":
    main()