---
title: "How to Connect an Electrical Conductivity Sensor to a Raspberry Pi"
description: "If you have a saltwater pool and are using a chlorinator to provide most of the chlorine then knowing the amount of dissolved salt in the water is crucial to…"
date: "2016-05-23"
updated: "2020-06-07"
categories: ["hardware", "pool-monitor", "projects", "sensors"]
hero: "/images/uploads/2016/06/salt.png"
heroAlt: "Raspberry Pi Electrical Conductivity Sensor"
---

If you have a saltwater pool and are using a chlorinator to provide most of the chlorine then knowing the amount of dissolved salt in the water is crucial to maintaining the health and safety of your pool.

Electrical Conductivity sensors provide a reading in micro-siemens, which is a measure of conductance (as opposed to resistance).  Using this we can calculate a salinity reading in parts per million(ppm).

The Atlas Scientific Electrical Conductivity sensor is an industrial grade sensor that works well with the [Raspberry Pi](http://amzn.to/1r9LiaT), it is fully submersible up to the BNC connector in saltwater. The sensor can work in serial or via the I2C protocol, for this project you will be configuring the sensor to use the I2C interface on the Pi.

To configure the Pi I am assuming that you are running the latest version of [Raspian](https://www.raspberrypi.org/downloads/raspbian/) and have the ability to connect to your Pi either through SSH with [putty](http://www.chiark.greenend.org.uk/~sgtatham/putty/download.html) and FTP with [Filezilla](https://filezilla-project.org/), or directly with a keyboard and monitor if you haven’t set-up your Pi yet then check out my [getting started](/getting-started/) section.

## Materials

In this tutorial I will be using the following materials:

- [Raspberry Pi](https://amzn.to/2JrkZJY) (2, 3 or 4)
- [Micro SD Card](https://amzn.to/2Sbdjyn)
- [Power Supply](https://amzn.to/2xFmIVq)
- [Atlas Scientific Electrical Conductivity Sensor Kit](http://amzn.to/1NFUdMd)
- [Breadboard](http://amzn.to/2kAS0If)
- [Jumper Wires](http://amzn.to/2jNiS8b)
- [Adafruit T-Cobbler Plus](https://amzn.to/2S8RFL3) (Optional)
- [Raspberry Pi Case](/10-best-raspberry-pi-3-cases-2017/) (Optional)

The first thing we need to do is enable the I2C interface on the Pi. This is done by entering the following at the command prompt to start the configuration tool

```bash
sudo raspi-config
```

select option 9 – Advanced Options  
 select option A7 – I2C  
 select “Yes” for all the questions and reboot the Pi

```bash
sudo reboot
```

**Note:** The GPIO pins 2&3 on the Pi have now been configured as the Serial Data Line (SDA) and Serial Clock Line (SCL) for use by the I2C protocol. The TX connection of the sensor circuit will connect to SDA (pin 2) on the Pi and the RX connection will go to the SCL (pin 3).

After the reboot ensure that all of the Raspbian packages are up to date by running the following commands.

```bash
sudo apt update
sudo apt dist-upgrade
sudo apt autoremove
sudo apt clean
```

Next, check/add the i2c tools package

```bash
sudo apt install i2c-tools
i2cdetect -y 1
```

This should produce the following without the sensor attached.

![i2c-detect](/images/uploads/2016/06/i2c-detect.png)

Now that we have our I2C module working correctly we can go ahead and connect our EC sensor.

When describing the physical pin connections I will be following the GPIO pin numbering convention shown below.

![gpio-numbers-pi2](/images/uploads/2016/06/gpio-numbers-pi2.png)

Firstly we need to get the EC circuit into the correct mode, when delivered the EC circuit will be in UART (serial) mode, the EC circuit has to be manually switched from UART mode to I2C mode. When this is done the EC circuit will have its I2C address set to 100 (0x64 Hexadecimal).

Using your breadboard perform the following actions

- Cut the power to the device
- Disconnect any jumper wires going from TX and RX to the Pi
- Short the PRB pin to the TX pin
- Power the device
- Wait for LED to change from Green to Blue
- Remove the short from the probe pin to the TX pin
- Power cycle the device

![ec-manual-i2c-config](/images/uploads/2016/06/ec-manual-i2c-config.png)

The device is now I2C mode.

The Pi and EC circuit are now configured so we can go ahead and connect it all together.

![Atlas Scientific Electrical Conductivity Sensor to Raspberry Pi Circuit diagram](/images/uploads/2016/06/ec-cct-pic.png)

Assuming that all of the parts are now mounted on your breadboard

- Connect the GND pin of the EC circuit to the ground pin of your RPi.
- Connect the TX(SDA) pin of the EC circuit to GPIO pin 2.
- Connect the RX(SCL) pin of the EC circuit to GPIO pin 3.

**Note:** Do Not Use jumper wires for these connections or your readings will not be accurate.  
![EC-Circuit-Connection-OK](/images/uploads/2016/06/EC-Circuit-Connection-OK.png)  
![EC-Circuit-Connection-Not-OK](/images/uploads/2016/06/EC-Circuit-Connection-Not-OK.png)

- The 2 PRB pins should be connected via your breadboard to the center and shield pins of your BNC connector.

**Note:** It makes no difference which way around the pins on the E.C. circuit are connected to the two BNC pins.

- Finally, power your EC circuit by connecting the Vcc pin to the +3.3V pin.

You can now run a quick test to prove that we are set up correctly, from the command prompt enter the following:

```bash
i2cdetect -y 1
```

you should see the following response, if not then check your connections, ensure the light on the EC circuit is blue and reboot your Pi.

![i2cdetect-output](/images/uploads/2016/06/i2cdetect-output.png)

In the image above I have 3 sensors connected to my Pi, the EC sensor connection is indicated by Hex value 64. The factory pre-set address for the EC sensor is 100 or 64 in hexadecimal as mentioned above, if you have more than 1 EC circuit connected then you will need to specify a different value. To do this we need to add some python code to our Pi.

Atlas Scientific provides the python code that I will be using here for interfacing with the EC Circuit.

We start by importing the required python modules

```python
import io  # used to create file streams
import fcntl  # used to access I2C parameters like addresses
import time  # used for sleep delay and timestamps
import string  # helps parse strings
```

Next, we add the class code to interface with the EC circuit (or any other Atlas Scientific circuit for that matter)

```python
class atlas_i2c:
    long_timeout = 1.5  # the timeout needed to query readings and
                        #calibrations
    short_timeout = .5  # timeout for regular commands
    default_bus = 1  # the default bus for I2C on the newer Raspberry Pis,
                     # certain older boards use bus 0
    default_address = 100  # the default address for the EC sensor

    def __init__(self, address=default_address, bus=default_bus):
        # open two file streams, one for reading and one for writing
        # the specific I2C channel is selected with bus
        # it is usually 1, except for older revisions where its 0
        # wb and rb indicate binary read and write
        self.file_read = io.open("/dev/i2c-" + str(bus), "rb", buffering=0)
        self.file_write = io.open("/dev/i2c-" + str(bus), "wb", buffering=0)

        # initializes I2C to either a user specified or default address
        self.set_i2c_address(address)

    def set_i2c_address(self, addr):
        # set the I2C communications to the slave specified by the address
        # The commands for I2C dev using the ioctl functions are specified in
        # the i2c-dev.h file from i2c-tools
        I2C_SLAVE = 0x703
        fcntl.ioctl(self.file_read, I2C_SLAVE, addr)
        fcntl.ioctl(self.file_write, I2C_SLAVE, addr)

    def write(self, string):
        # appends the null character and sends the string over I2C
        string += "
```
