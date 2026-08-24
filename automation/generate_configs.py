import os
import yaml
from jinja2 import Environment, FileSystemLoader

# Paths

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_FILE = os.path.join(BASE_DIR, "data","devices.yaml")
TEMPLATE_DIR = os.path.join(BASE_DIR,"templates")
OUTPUT_DIR = os.path.join(BASE_DIR,"configs","layer2")

os.makedirs(OUTPUT_DIR,exist_ok=True)

print(f"*** Reading data from: {DATA_FILE}")
print(f"*** Templates DIR: {TEMPLATE_DIR}")
print(f"*** Output DIR: {OUTPUT_DIR}")


# Validate files

if not os.path.exists(DATA_FILE):
    print(f"!!! ERROR: {DATA_FILE} not found.")
    exit(1)

# Opend and read files
with open(DATA_FILE,"r") as fileconf:
    data = yaml.safe_load(fileconf)


# Find variables switches
if not data or "switches" not in data:
    print(f"!!! ERROR: YAML file is empty or do not have key word 'switches'.")
    print(f"!!! Content: {data}")
    exit(1)

switches = data["switches"]
print(f"*** Have found {len(switches)} switches config.\n")


# Read and write configurations
env =  Environment(loader=FileSystemLoader(TEMPLATE_DIR),trim_blocks=True,lstrip_blocks=True)
template = env.get_template("layer2.j2")

for switch in switches:
    name = switch.get("name", "UNKNOWN")
    rendered_config = template.render(switch=switch)
    output_path = os.path.join(OUTPUT_DIR,f"{name}_L2.cfg")

    with open(output_path,"w") as out:
        out.write(rendered_config)
    print(f"[+] Generated: {output_path}")

print("\n !!! Process complete.")
