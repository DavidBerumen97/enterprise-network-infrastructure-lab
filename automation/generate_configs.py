import os
import sys
import argparse
import yaml
from jinja2 import Environment, FileSystemLoader

# Paths

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_FILE = os.path.join(BASE_DIR, "data","devices.yaml")
TEMPLATE_DIR = os.path.join(BASE_DIR,"templates")

OUTPUT_DIR_L2= os.path.join(BASE_DIR,"configs","layer2")
OUTPUT_DIR_L3= os.path.join(BASE_DIR,"configs","layer3")

os.makedirs(OUTPUT_DIR_L2,exist_ok=True)
os.makedirs(OUTPUT_DIR_L3,exist_ok=True)


print(f"*** Reading data from: {DATA_FILE}")
print(f"*** Templates DIR: {TEMPLATE_DIR}")
print(f"*** Output DIR: {OUTPUT_DIR_L2}")


if not os.path.exists(DATA_FILE):
    print(f"!!! ERROR: {DATA_FILE} not found.")
    sys.exit(1)

# Open and read files
with open(DATA_FILE,"r") as fileconf:
    data = yaml.safe_load(fileconf)


# Read and write configurations
env =  Environment(loader=FileSystemLoader(TEMPLATE_DIR),trim_blocks=True,lstrip_blocks=True)
template_l2 = env.get_template("layer2.j2")
template_l3 = env.get_template("layer3.j2")

switches = data.get("switches",[])
routers = data.get("routers",[])

# Layer 2 Configuration
print("\n" + "=" * 45)
print(" Config Generator (Layer 2)")
print("=" * 45)
for sw in switches:
    rendered = template_l2.render(switch=sw)
    out_path = os.path.join(OUTPUT_DIR_L2,f"{sw['name']}_L2.cfg")
    with open(out_path,"w") as f:
        f.write(rendered)
    print(f"L2 generated: {out_path}")

# Layer 3 configuration
print("\n" + "=" * 45)
print(" Config Generator (Layer 3)")
print("=" * 45)
for sw in switches:
    if "svis" in sw or "routed_interfaces" in sw:
        rendered = template_l3.render(device=sw)
        out_path = os.path.join(OUTPUT_DIR_L3,f"{sw['name']}_L3.cfg")
        with open(out_path,"w") as f:
            f.write(rendered)
        print(f"L3 generated: {out_path}")

for rtr in routers:
    rendered = template_l3.render(device=rtr)
    out_path = os.path.join(OUTPUT_DIR_L3,f"{rtr['name']}_L3.cfg")
    with open(out_path,"w") as f:
        f.write(rendered)
    print(f"L3 generated: {out_path}")
        
print("\n !!!Process complete")
