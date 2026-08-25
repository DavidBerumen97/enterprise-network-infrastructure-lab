import os
import yaml
import sys
import argparse
from netmiko import ConnectHandler
from netmiko.exceptions import NetmikoTimeoutException, NetmikoAuthenticationException

# Paths
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_FILE = os.path.join(BASE_DIR,"data","devices.yaml")

CONFIG_DIR_L2= os.path.join(BASE_DIR,"configs","layer2")
CONFIG_DIR_L3= os.path.join(BASE_DIR,"configs","layer3")

# Credentials
SSH_USER = "admin"
SSH_PASSWORD = "AdminPass123!"
ENABLE_PASS = "Cisco123!"

# Inventory
def load_invetory():
    if not os.path.exists(DATA_FILE):
        print(f"!!!ERROR: {DATA_FILE} NOT FOUND IT")
        sys.exit(1)
    with open(DATA_FILE,"r") as file:
        data = yaml.safe_load(file)
    return data

# send and write configurations
def deploy_device(name,ip,config_files):
    print("\n"+"="*45)
    print(f"Connecting to {name} / {ip} ...")

    device_paramaters = {
        "device_type":"cisco_ios",
        "host":ip,
        "username":SSH_USER,
        "password":SSH_PASSWORD,
        "secret":ENABLE_PASS,
        "timeout":30
    }

    try:
        connection = ConnectHandler(**device_paramaters)
        connection.enable()
        print(f"SSH connection succesfull {name}")

        for label,cfg_path in config_files:
            if not os.path.exists(cfg_path):
                print(f"!!!FILE {label} do not foung on: {cfg_path}")
                continue

            with open(cfg_path,"r") as f:
                configuration_lines = [line.strip() for line in f if line.strip() and not line.startswith("!")]

            if configuration_lines:
                print(f"Applying {len(configuration_lines)} configuration on {label}...")
                connection.send_config_set(configuration_lines)
        # save on device
        connection.save_config()
        print(f"!!! Confiuration applied and written on device {name}.")

        connection.disconnect()
    except NetmikoTimeoutException:
        print(f"!!! ERROR timeout on device {name} / {ip}")
    except NetmikoAuthenticationException:
        print(f"!!!ERROR Authentication on device {name} / {ip}")
    except Exception as e:
        print(f"!!!ERROR unexpected on {name} / {ip}: {e}")

# main function
def main():
    data = load_invetory()
    switches = data.get("switches",[])
    routers = data.get("routers",[])

    all_names = [sw["name"] for sw in switches] + [rtr["name"] for rtr in routers]

    parser = argparse.ArgumentParser(description="Select one or all devices on network")
    parser.add_argument("-d","--device",help="Device name or 'all'",default=None)
    args = parser.parse_args()

    target = args.device

    if not target:
        print("\n"+"="*45)
        print(f"Available devices {', '.join(all_names)}")
        print("Write all to deply all devices configs.\n")
        target = input("Select option: ").strip()

    is_all = target.lower()=="all"

    for sw in switches:
        name = sw["name"]
        ip = sw["mgmt_ip"]

        if not is_all and name.lower() != target.lower():
            continue

        configs_to_apply = []

        l2_path = os.path.join(CONFIG_DIR_L2,f"{name}_L2.cfg")
        if os.path.exists(l2_path):
            configs_to_apply.append(("Layer 2",l2_path))

        if sw.get("svis") or sw.get("routed_interfaces"):
            l3_path = os.path.join(CONFIG_DIR_L3,f"{name}_L3.cfg")
            if os.path.exists(l3_path):
                configs_to_apply.append(("Layer 3",l3_path))

        deploy_device(name,ip,configs_to_apply)

    for rtr in routers:
        name = rtr["name"]
        ip = rtr["mgmt_ip"]

        if not is_all and name.lower() != target.lower():
            continue

        configs_to_apply = []
        l3_path = os.path.join(CONFIG_DIR_L3,f"{name}_L3.cfg")
        if os.path.exists(l3_path):
            configs_to_apply.append(("Layer 3",l3_path))

        deploy_device(name,ip,configs_to_apply)

    if not is_all and target.lower() not in [n.lower() for n in all_names]:
        print(f"\n!!! Device {target} not found it.")

    print("!!!Process complete")    



if __name__ == "__main__":
    main()