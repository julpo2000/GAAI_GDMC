# City generator for the Generative Design in Minecraft Competition (GDMC)

**Authors:**
- Vincent Prins
- Arthur van der Staaij
- Julian Poelsma
- Jelmer Prins
- Thera Smit

This file contains setup and running instructions for this submission.

## Setup

### Installing the Python dependencies

All required Python dependencies are listed in `requirements.txt`. To install
them, run the following command (optionally from within a Python virtual
environment):
```sh
python3 -m pip install -r requirements.txt
```

### Installing the GDMC HTTP interface mod

This program uses the GDMC HTTP interface mod to interface with Minecraft. To
install it, follow the instructions at
https://github.com/nilsgawlik/gdmc_http_interface/wiki/Installation

## Running the program

To run the program, take the following steps:
1. Launch a Minecraft instance with the GDMC HTTP interface mod loaded.
2. Enter a Minecraft world.
3. Use the in-game `/setbuildarea` command to set the area in which to build a
   city.
4. Execute `./src/main.py`.

There are a few optional command-line arguments that affect the generation.
Use `./src/main.py --help` for a full listing.
