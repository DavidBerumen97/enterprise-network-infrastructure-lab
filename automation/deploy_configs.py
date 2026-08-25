import os
import yaml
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

# Inventory
with open(DATA_FILE,"r") as file:
    data = yaml.safe_load(file)

#Switches configuration    
for switch in data.get("switches",[]):
    name = switch["name"]
    ip = switch["mgmt_ip"]
    configuration_file_l2 = os.path.join(CONFIG_DIR_L2, f"{name}_L2.cfg")
    configuration_file_l3 = None

    if not os.path.exists(configuration_file_l2):
        print(f"!!! File configuration {name} not found on {configuration_file_l2}")
        continue


    device_paramaters = {
        "device_type":"cisco_ios",
        "host":ip,
        "username":SSH_USER,
        "password":SSH_PASSWORD,
        "secret":"Cisco123!",
        "timeout":30
    }

    if "svis" in switch or "routed_interfaces":
        l3_path = os.path.join(CONFIG_DIR_L3,f"{name}_L3.cfg")
        if os.path.exists(l3_path):
            configuration_file_l3 = l3_path

    print("\n" + "="*50)
    print(f"*** Connecting to {name} ({ip})")

    try:
        connection = ConnectHandler(**device_paramaters)
        connection.enable()
        print(f"SSH connection succesfull {name}")

        with open(configuration_file_l2,"r") as f:
            configuration_lines_l2 = [line.strip() for line in f if line.strip() and not line.startswith("!")]

        print(f"Applying {len(configuration_lines_l2)} Layer 2 configuration...")
        connection.send_config_set(configuration_lines_l2)

        if configuration_file_l3:
            with open(configuration_file_l3,"r") as f3:
                configuration_l3_lines = [line.strip() for line in f3 if line.strip() and not line.startswith("!")]
            print(f"Applying {len(configuration_l3_lines)} Layer 3 configuration...")
            connection.send_config_set(configuration_l3_lines)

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


#Routers configuration
for rtr in data.get("routers",[]):
    name = rtr["name"]
    ip = rtr["mgmt_ip"]
    configuration_file = os.path.join(CONFIG_DIR_L3, f"{name}_L3.cfg")

    if not os.path.exists(configuration_file):
        print(f"!!! File configuration {name} not found on {configuration_file}")
        continue

    print("\n" + "="*50)
    print(f"*** Connecting to {name} ({ip})")

    device_paramaters = {
        "device_type":"cisco_ios",
        "host":ip,
        "username":SSH_USER,
        "password":SSH_PASSWORD,
        "secret":"Cisco123!",
        "timeout":30
    }

    try:
        connection = ConnectHandler(**device_paramaters)
        connection.enable()
        print(f"SSH connection succesfull {name}")

        with open(configuration_file,"r") as f:
            configuration_lines = [line.strip() for line in f if line.strip() and not line.startswith("!")]

        print(f"Applying {len(configuration_lines)} Layer 3 configuration...")
        output = connection.send_config_set(configuration_lines)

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


print("Deploy finished.")