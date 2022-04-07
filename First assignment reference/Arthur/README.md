# MGAIA - Assignment 1

This file contains setup and running instructions for this submission.

## Setup

### Installing the GDPC dependency

This program depends on GDPC v5.0 (Manicule). To install it, use:
```
pip3 install git+https://github.com/nilsgawlik/gdmc_http_client_python@v5.0
```
This can optionally be done in a Python virtual environment.

### Installing the GDMC HTTP interface mod

To install the GDMC HTTP interface mod, which our program uses to interface with
Minecraft, follow the instructions at
https://github.com/nilsgawlik/gdmc_http_interface/wiki/Installation

## Running the program

To run the program, take the following steps:
1. Launch a Minecraft instance with the GDMC HTTP interface mod loaded.
2. Enter a Minecraft world.
3. Use the in-game `/setbuildarea` command to set the area in which to build a
   house.
4. Execute `./src/main.py`.
